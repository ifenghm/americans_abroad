"""
CLI interface using the `rich` library for formatted terminal output.
"""

import sys
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import box
from rich.progress import Progress, SpinnerColumn, TextColumn

from . import data_gov, fvap, analysis

console = Console()


def _spinner(label: str):
    return Progress(SpinnerColumn(), TextColumn(f"[cyan]{label}[/cyan]"), transient=True)


# --------------------------------------------------------------------------- #
#  Commands
# --------------------------------------------------------------------------- #

def cmd_search_datasets(query: str = "americans abroad"):
    """Search data.gov for datasets related to Americans abroad."""
    with _spinner(f"Searching data.gov for '{query}'...") as p:
        p.add_task("")
        results = data_gov.search(query, rows=15)

    if not results:
        console.print("[red]No datasets found.[/red]")
        return

    table = Table(title=f"data.gov Results: '{query}'", box=box.ROUNDED, show_lines=True)
    table.add_column("#", style="dim", width=3)
    table.add_column("Title", style="bold", max_width=55)
    table.add_column("Organization", max_width=25)
    table.add_column("Format(s)", max_width=20)

    for i, ds in enumerate(results, 1):
        org = ds.get("organization", {}) or {}
        org_name = org.get("title", "—") if isinstance(org, dict) else "—"
        formats = ", ".join(
            set(r.get("format", "") for r in ds.get("resources", []) if r.get("format"))
        ) or "—"
        table.add_row(str(i), ds.get("title", "Untitled"), org_name, formats)

    console.print(table)


def cmd_discover():
    """Search data.gov across all Americans-abroad-related terms."""
    with _spinner("Discovering all relevant datasets on data.gov...") as p:
        p.add_task("")
        results = data_gov.search_all_terms()

    console.print(Panel(
        f"Found [bold green]{len(results)}[/bold green] unique datasets across {len(data_gov.SEARCH_TERMS)} search terms.",
        title="data.gov Discovery", border_style="green"
    ))

    table = Table(box=box.SIMPLE_HEAVY, show_lines=False)
    table.add_column("Title", style="bold", max_width=60)
    table.add_column("Organization", max_width=30)
    table.add_column("Modified", max_width=12)

    for ds in results:
        org = ds.get("organization", {}) or {}
        org_name = org.get("title", "—") if isinstance(org, dict) else "—"
        modified = (ds.get("metadata_modified", "") or "")[:10]
        table.add_row(ds.get("title", "Untitled"), org_name, modified)

    console.print(table)



def cmd_fvap():
    """Show FVAP overseas voter data by state and by region."""
    with _spinner("Loading FVAP overseas voter data...") as p:
        p.add_task("")
        state_df = fvap.get_uocava_by_state()
        region_df = fvap.get_overseas_population_estimates()

    # State table (top 15)
    state_table = Table(
        title="Top States: Overseas Ballots Transmitted (2022)", box=box.ROUNDED
    )
    state_table.add_column("Rank", style="dim", width=5)
    state_table.add_column("State", style="bold")
    state_table.add_column("Ballots Transmitted", justify="right")
    for i, row in state_df.head(15).iterrows():
        state_table.add_row(
            str(i + 1),
            row["State"],
            f"{row['Overseas Ballots Transmitted (2022)']:,}",
        )
    console.print(state_table)

    # Region table
    region_table = Table(
        title="Estimated U.S. Citizens Abroad by Region (FVAP OCPA 2016)", box=box.ROUNDED
    )
    region_table.add_column("Region", style="bold")
    region_table.add_column("Estimated Citizens", justify="right")
    for _, row in region_df.iterrows():
        region_table.add_row(row["Region"], f"{row['Estimated U.S. Citizens']:,}")
    console.print(region_table)

    total = region_df["Estimated U.S. Citizens"].sum()
    console.print(f"\n[bold]Total estimated U.S. citizens abroad:[/bold] {total:,}\n")

    with _spinner("Saving charts...") as p:
        p.add_task("")
        out1 = analysis.plot_fvap_by_state(state_df)
        out2 = analysis.plot_overseas_population(region_df)
    for out in [out1, out2]:
        if out:
            console.print(f"[green]Chart saved:[/green] {out}")


def cmd_fvap_reports():
    """List available FVAP research reports."""
    with _spinner("Fetching FVAP reports list...") as p:
        p.add_task("")
        reports = fvap.fetch_reports_list()

    if not reports:
        console.print("[yellow]Could not retrieve FVAP reports list (check connectivity).[/yellow]")
        return

    table = Table(title="Available FVAP Reports", box=box.ROUNDED, show_lines=True)
    table.add_column("#", style="dim", width=4)
    table.add_column("Title", style="bold", max_width=60)
    table.add_column("URL", max_width=60, overflow="fold")
    for i, r in enumerate(reports[:20], 1):
        table.add_row(str(i), r["title"], r["url"])
    console.print(table)


def cmd_all():
    """Run all data fetches and save all charts."""
    console.rule("[bold]Americans Abroad — Full Report[/bold]")
    cmd_discover()
    console.rule()
    cmd_fvap()


def run_cli():
    import argparse

    parser = argparse.ArgumentParser(
        description="Pull US government data about Americans living abroad.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Commands:
  discover      Search data.gov across all relevant terms
  search        Search data.gov with a custom query
  fvap          Show FVAP overseas voter data and population estimates
  fvap-reports  List available FVAP research reports
  all           Run all commands
        """,
    )
    parser.add_argument(
        "command",
        choices=["discover", "search", "fvap", "fvap-reports", "all"],
        help="Command to run",
    )
    parser.add_argument("--query", "-q", default="americans abroad", help="Search query (for 'search' command)")

    args = parser.parse_args()

    dispatch = {
        "discover": cmd_discover,
        "search": lambda: cmd_search_datasets(args.query),
        "fvap": cmd_fvap,
        "fvap-reports": cmd_fvap_reports,
        "all": cmd_all,
    }

    try:
        dispatch[args.command]()
    except KeyboardInterrupt:
        console.print("\n[yellow]Interrupted.[/yellow]")
        sys.exit(0)
