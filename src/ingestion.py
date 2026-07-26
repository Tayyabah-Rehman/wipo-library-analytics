"""
Stage 1: Data ingestion
Maps to WIPO WKC duty (a): "Collect, validate, and manage quantitative and
qualitative data relating to library services, digital collections, and
information resources."

Pulls real bibliometric/research-output records from the OpenAlex API
(free, no key required) to simulate library repository / usage data.
Swap `fetch_from_openalex` for a real OAI-PMH or DSpace endpoint if you
have access to one later.
"""

import requests
import pandas as pd
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "library.db"
OPENALEX_URL = "https://api.openalex.org/works"


def fetch_from_openalex(topic: str = "intellectual property", per_page: int = 100, pages: int = 3) -> pd.DataFrame:
    """Fetch works matching a topic, paginated, and return a flat DataFrame."""
    records = []
    cursor = "*"
    for _ in range(pages):
        params = {
            "search": topic,
            "per-page": per_page,
            "cursor": cursor,
        }
        resp = requests.get(OPENALEX_URL, params=params, timeout=30)
        resp.raise_for_status()
        payload = resp.json()

        for w in payload.get("results", []):
            records.append({
                "openalex_id": w.get("id"),
                "title": w.get("title"),
                "publication_year": w.get("publication_year"),
                "cited_by_count": w.get("cited_by_count", 0),
                "is_oa": (w.get("open_access") or {}).get("is_oa", False),
                "primary_topic": ((w.get("primary_topic") or {}).get("display_name")),
                "host_venue": ((w.get("primary_location") or {}).get("source") or {}).get("display_name"),
                "doi": w.get("doi"),
                "authors": "; ".join(
                    a.get("author", {}).get("display_name", "")
                    for a in w.get("authorships", [])
                ),
            })

        cursor = payload.get("meta", {}).get("next_cursor")
        if not cursor:
            break

    return pd.DataFrame(records)


def save_to_db(df: pd.DataFrame, table_name: str = "raw_records") -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    df.to_sql(table_name, conn, if_exists="replace", index=False)
    conn.close()
    print(f"Saved {len(df)} records to {DB_PATH} (table: {table_name})")


if __name__ == "__main__":
    df = fetch_from_openalex(topic="intellectual property", pages=2)
    save_to_db(df)
    print(df.head())
