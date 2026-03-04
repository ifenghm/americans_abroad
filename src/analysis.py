"""
Analysis and visualization for Americans abroad data.
"""

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
from pathlib import Path
from typing import Optional

OUTPUT_DIR = Path("output")

sns.set_theme(style="whitegrid", palette="muted")


def _ensure_output_dir():
    OUTPUT_DIR.mkdir(exist_ok=True)



def plot_fvap_by_state(df: pd.DataFrame, top_n: int = 20, save: bool = True) -> Optional[Path]:
    """Horizontal bar chart of top states by overseas ballot transmission."""
    _ensure_output_dir()
    count_col = [c for c in df.columns if c != "State"][0]
    top = df.nlargest(top_n, count_col)

    fig, ax = plt.subplots(figsize=(10, 8))
    ax.barh(top["State"][::-1], top[count_col][::-1], color="#2ca02c")
    ax.set_title(
        f"Top {top_n} States: Overseas Ballots Transmitted (2022 Election)",
        fontsize=13, fontweight="bold",
    )
    ax.set_xlabel("Ballots Transmitted to Overseas Citizens")
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))
    plt.tight_layout()

    if save:
        out = OUTPUT_DIR / "fvap_by_state.png"
        fig.savefig(out, dpi=150)
        plt.close(fig)
        return out
    plt.show()
    return None


def plot_overseas_population(df: pd.DataFrame, save: bool = True) -> Optional[Path]:
    """Pie / bar chart of estimated U.S. citizens abroad by region."""
    _ensure_output_dir()
    count_col = "Estimated U.S. Citizens"

    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.barh(df["Region"][::-1], df[count_col][::-1] / 1_000, color="#d62728")
    ax.set_title(
        "Estimated U.S. Citizens Living Abroad by Region (FVAP OCPA 2016)",
        fontsize=13, fontweight="bold",
    )
    ax.set_xlabel("Estimated U.S. Citizens (thousands)")
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}K"))
    plt.tight_layout()

    if save:
        out = OUTPUT_DIR / "overseas_population_by_region.png"
        fig.savefig(out, dpi=150)
        plt.close(fig)
        return out
    plt.show()
    return None
