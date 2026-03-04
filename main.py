"""
Americans Abroad Data Explorer
==============================
Fetches and analyzes US government data about Americans living abroad.

Data sources:
  - data.gov CKAN API        (federal open data catalog)
  - FVAP (fvap.gov)          (overseas voter / citizen population data)

Usage:
  python main.py discover
  python main.py fvap
  python main.py fvap-reports
  python main.py search --query "overseas american voters"
  python main.py all
"""

from src.cli import run_cli

if __name__ == "__main__":
    run_cli()
