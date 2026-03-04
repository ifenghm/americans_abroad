# Americans Abroad Data Explorer

A command-line tool that fetches and visualizes US government data about Americans living abroad.

**Data sources:**
- [data.gov](https://data.gov) — Federal open data catalog (CKAN API)
- [travel.state.gov](https://travel.state.gov) — Historical passport issuance statistics (1996–present)
- [FVAP (fvap.gov)](https://www.fvap.gov) — Overseas voter participation and US citizen population estimates by region

## Data Model

### FVAP schema

```mermaid
erDiagram
    FVAP_SOURCE {
        string agency "Federal Voting Assistance Program"
        string url "fvap.gov"
    }
    UOCAVA_BY_STATE {
        string state PK
        int overseas_ballots_transmitted
        int source_year "2022 (hardcoded)"
    }
    OVERSEAS_POPULATION_BY_REGION {
        string region PK
        int estimated_us_citizens
        int source_year "2016 (hardcoded)"
    }
    FVAP_SOURCE ||--o{ UOCAVA_BY_STATE : "2022 ESB report (50 states)"
    FVAP_SOURCE ||--o{ OVERSEAS_POPULATION_BY_REGION : "OCPA report (9 regions)"
```

### Overseas population by region (2016 estimates)

```mermaid
pie title Estimated U.S. Citizens Abroad by Region (2016)
    "Western Europe" : 1637000
    "North America (excl. USA)" : 1060000
    "East Asia & Pacific" : 870000
    "Latin America & Caribbean" : 860000
    "Middle East & North Africa" : 290000
    "Other / Unknown" : 273000
    "Sub-Saharan Africa" : 180000
    "South & Central Asia" : 120000
    "Eastern Europe & Central Asia" : 110000
```

## Installation

Requires Python 3.12+.

```bash
git clone <repo-url>
cd americans_abroad
pip install -r requirements.txt
```

## Usage

```bash
# Search data.gov across all relevant terms
python main.py discover

# Show overseas voter and population data
python main.py fvap

# List available FVAP research reports
python main.py fvap-reports

# Custom search on data.gov
python main.py search --query "overseas american voters"

# Run everything and generate all visualizations
python main.py all
```

The `all` command generates three PNG charts in the `output/` directory:

| File | Contents | Type |
|------|----------|------|
| `output/fvap_by_state.png` | Top 20 states by overseas ballot transmission (2022) | Bar |
| `output/overseas_population_by_region.png` | Estimated US citizens abroad by world region | Bar

## Deployment

This is a local CLI tool with no server component. To run it in an automated or scheduled context:

**As a cron job:**
```bash
# Run daily and save output
0 8 * * * cd /path/to/americans_abroad && python main.py all >> logs/run.log 2>&1
```

**In a virtual environment (recommended for servers):**
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-lock.txt   # use pinned lockfile for reproducibility
python main.py all
```

Use `requirements-lock.txt` (fully pinned) instead of `requirements.txt` for reproducible deployments.
