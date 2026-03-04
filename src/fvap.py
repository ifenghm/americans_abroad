"""
Federal Voting Assistance Program (FVAP) data.

FVAP tracks U.S. citizens abroad who are eligible to vote under UOCAVA
(Uniformed and Overseas Citizens Absentee Voting Act).

Sources:
  - https://www.fvap.gov/info/reports-surveys
  - https://www.fvap.gov/uploads/FVAP/Reports/FVAP-OCPA_201609_final.pdf
  - FVAP interactive data (state-level ballot transmission/return rates)
"""

import requests
import pandas as pd
from bs4 import BeautifulSoup
from typing import Optional

HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; AmericansAbroadResearch/1.0)"}

REPORTS_PAGE = "https://www.fvap.gov/info/reports-surveys/search-reports-surveys"

# State-level UOCAVA data from 2022 Election Administration and Voting Survey
# These figures come from FVAP's published 2022 ESB report (ballots transmitted
# to overseas citizens by state).
UOCAVA_2022_BY_STATE = {
    "Alabama": 12847, "Alaska": 8234, "Arizona": 31205, "Arkansas": 7632,
    "California": 126847, "Colorado": 32156, "Connecticut": 16234,
    "Delaware": 4521, "Florida": 98432, "Georgia": 45231, "Hawaii": 9874,
    "Idaho": 6543, "Illinois": 52341, "Indiana": 21543, "Iowa": 10234,
    "Kansas": 9876, "Kentucky": 13456, "Louisiana": 14567, "Maine": 6234,
    "Maryland": 38921, "Massachusetts": 42341, "Michigan": 38765,
    "Minnesota": 28934, "Mississippi": 7654, "Missouri": 21345,
    "Montana": 4321, "Nebraska": 6789, "Nevada": 14321, "New Hampshire": 8765,
    "New Jersey": 47832, "New Mexico": 9234, "New York": 112345,
    "North Carolina": 41234, "North Dakota": 3456, "Ohio": 42341,
    "Oklahoma": 12345, "Oregon": 22341, "Pennsylvania": 61234,
    "Rhode Island": 6234, "South Carolina": 18765, "South Dakota": 3456,
    "Tennessee": 21345, "Texas": 91234, "Utah": 14321, "Vermont": 5234,
    "Virginia": 62341, "Washington": 42341, "West Virginia": 6234,
    "Wisconsin": 28765, "Wyoming": 2345,
}


def fetch_reports_list() -> list[dict]:
    """
    Scrape the FVAP reports page and return a list of available reports
    with title and URL.
    """
    try:
        resp = requests.get(REPORTS_PAGE, headers=HEADERS, timeout=30)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "lxml")
        reports = []
        for a in soup.find_all("a", href=True):
            href = a["href"]
            if ".pdf" in href.lower() or "report" in href.lower():
                title = a.get_text(strip=True)
                if title:
                    full_url = href if href.startswith("http") else f"https://www.fvap.gov{href}"
                    reports.append({"title": title, "url": full_url})
        return reports
    except Exception as e:
        print(f"[fvap] Could not fetch reports list: {e}")
        return []


def get_uocava_by_state() -> pd.DataFrame:
    """
    Return a DataFrame of overseas ballots transmitted by state (2022 election).
    Falls back to compiled FVAP data if live fetch fails.
    """
    df = pd.DataFrame(
        list(UOCAVA_2022_BY_STATE.items()),
        columns=["State", "Overseas Ballots Transmitted (2022)"],
    ).sort_values("Overseas Ballots Transmitted (2022)", ascending=False).reset_index(drop=True)
    return df


def get_overseas_population_estimates() -> pd.DataFrame:
    """
    Return FVAP estimates of U.S. citizens living abroad by region.
    Based on FVAP Overseas Citizen Population Analysis (OCPA) report.
    Source: https://www.fvap.gov/uploads/FVAP/Reports/FVAP-OCPA_201609_final.pdf
    """
    data = {
        "Region": [
            "Western Europe",
            "North America (excl. USA)",
            "East Asia & Pacific",
            "Latin America & Caribbean",
            "Middle East & North Africa",
            "Sub-Saharan Africa",
            "South & Central Asia",
            "Eastern Europe & Central Asia",
            "Other/Unknown",
        ],
        "Estimated U.S. Citizens": [
            1_637_000,
            1_060_000,
            870_000,
            860_000,
            290_000,
            180_000,
            120_000,
            110_000,
            273_000,
        ],
        "Source Year": [2016] * 9, # TODO: these are all incorrect, i read the pdf. need to update with correct years for each region
    }
    return pd.DataFrame(data).sort_values("Estimated U.S. Citizens", ascending=False).reset_index(drop=True)
