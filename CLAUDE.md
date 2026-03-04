# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
# Install dependencies
pip install -r requirements.txt

# Run the CLI
python main.py discover          # Search data.gov for all relevant terms
python main.py fvap              # Show overseas voter and population data
python main.py fvap-reports      # List available FVAP research reports
python main.py search --query "overseas american voters"  # Custom search
python main.py all               # Run everything and generate all visualizations
```

There is no test suite, linter, or build step configured.

## Architecture

Python 3.12 CLI tool that aggregates US government data about Americans living abroad from three sources, then visualizes results.

**Layered structure:**
- **Data layer** (`src/data_gov.py`, `src/fvap.py`, `src/passport.py`) — Each module handles one data source (API calls or HTML scraping)
- **Analysis layer** (`src/analysis.py`) — Transforms fetched data into charts saved to `output/`
- **CLI layer** (`src/cli.py`) — Rich-formatted terminal UI; dispatches commands and renders tables/panels/spinners
- **Entry point** (`main.py`) — Argument parsing via argparse, delegates to `cli.py`

**Data sources:**
- `data_gov.py`: CKAN REST API at data.gov; searches 6 predefined terms
- `fvap.py`: Scrapes report list from fvap.gov; also contains hardcoded 2022 ballot transmission data (50 states) and 2016 population estimates (9 regions)

**Output:** Charts are written to `output/` as PNG files (`fvap_by_state.png`, `overseas_population_by_region.png`).

**Web scraping:** All HTTP requests use a custom User-Agent header (`AmericansAbroadResearch/1.0`). HTML parsing uses BeautifulSoup + lxml.

**Source note:** FVAP (fvap.gov) is the primary reliable source for Americans living abroad. Non-immigrant visa data (travel.state.gov/visas) tracks foreign nationals entering the US — the opposite of this project's scope and should not be used.

## URL Audit Log

All URLs checked during development. Do not retry 404s without a new lead.

### travel.state.gov — passport statistics (all 404 as of 2026-03-03)
- `https://travel.state.gov/content/travel/en/about-us/reports-and-statistics/statistics.html` — 404
- `https://travel.state.gov/content/travel/en/about-us/reports-and-statistics/statistics/passport-statistics.html` — 404
- `https://travel.state.gov/content/travel/en/passports/passport-statistics.html` — 404
- `https://travel.state.gov/content/travel/en/passports/need-passport/passport-statistics.html` — 404
- `https://travel.state.gov/content/travel/en/about-us/passport-statistics.html` — 404
- `https://travel.state.gov/content/travel/en/passports/Passport-Statistics.html` — 404
- `https://travel.state.gov/content/dam/passports/content-page-resources/Passport-Statistics.pdf` — 404
- `https://travel.state.gov/content/dam/passports/Passport-Statistics.xlsx` — 404

### travel.state.gov — pages that ARE live
- `https://travel.state.gov/content/travel/en/about-us/reports-and-statistics.html` — 200 (index page, no passport stats links found)
- `https://travel.state.gov/content/travel/en/passports.html` — 200 (uses `pptArchiveData` JS component, no direct data URL exposed)
