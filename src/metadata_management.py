"""
Stage 2: Metadata management
Maps to WIPO WKC duty (a) and the "metadata management" skill requirement.

Normalizes raw ingested records into a consistent, Dublin-Core-inspired
schema so downstream retrieval, KPI, and impact-analysis modules can rely
on stable field names regardless of the original source format.
"""

import html
import sqlite3
import pandas as pd
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "library.db"

# Dublin Core inspired canonical schema
SCHEMA = [
    "record_id", "title", "creator", "subject", "date",
    "identifier", "source", "is_open_access", "citation_count",
]


def load_raw(table_name: str = "raw_records") -> pd.DataFrame:
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql(f"SELECT * FROM {table_name}", conn)
    conn.close()
    return df


def normalize(df: pd.DataFrame) -> pd.DataFrame:
    clean = pd.DataFrame()
    clean["record_id"] = df["openalex_id"]
    clean["title"] = df["title"].fillna("Untitled").apply(html.unescape).str.strip()
    clean["creator"] = df["authors"].fillna("Unknown").apply(html.unescape)
    clean["subject"] = df["primary_topic"].fillna("Uncategorized")
    clean["date"] = pd.to_numeric(df["publication_year"], errors="coerce")
    clean["identifier"] = df["doi"].fillna("")
    clean["source"] = df["host_venue"].fillna("Unknown venue")
    clean["is_open_access"] = df["is_oa"].fillna(False)
    clean["citation_count"] = pd.to_numeric(df["cited_by_count"], errors="coerce").fillna(0).astype(int)

    # Deduplicate on record_id, drop rows with no title
    clean = clean.drop_duplicates(subset="record_id")
    clean = clean[clean["title"] != ""]
    return clean.reset_index(drop=True)


def save_clean(df: pd.DataFrame, table_name: str = "clean_records") -> None:
    conn = sqlite3.connect(DB_PATH)
    df.to_sql(table_name, conn, if_exists="replace", index=False)
    conn.close()
    print(f"Saved {len(df)} normalized records to table '{table_name}'")


if __name__ == "__main__":
    raw = load_raw()
    clean = normalize(raw)
    save_clean(clean)
    print(clean.head())