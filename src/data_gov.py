"""
data.gov CKAN API client.
Searches the federal open data catalog for datasets about Americans abroad.
"""

import requests
from typing import Optional

BASE_URL = "https://catalog.data.gov/api/3/action"

SEARCH_TERMS = [
    "americans abroad",
    "american citizens overseas",
    "overseas voters UOCAVA",
    "passport issuance statistics",
    "social security beneficiaries abroad",
    "consular affairs statistics",
]


def search(query: str, rows: int = 10) -> list[dict]:
    """Search data.gov datasets via CKAN API."""
    resp = requests.get(
        f"{BASE_URL}/package_search",
        params={"q": query, "rows": rows, "sort": "score desc"},
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json().get("result", {}).get("results", [])


def get_dataset(dataset_id: str) -> dict:
    """Get full metadata for a specific dataset by ID or slug."""
    resp = requests.get(
        f"{BASE_URL}/package_show",
        params={"id": dataset_id},
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json().get("result", {})


def search_all_terms(rows_per_term: int = 5) -> list[dict]:
    """Search across all relevant terms and deduplicate results."""
    seen = set()
    results = []
    for term in SEARCH_TERMS:
        for ds in search(term, rows=rows_per_term):
            if ds["id"] not in seen:
                seen.add(ds["id"])
                results.append(ds)
    return results
