"""
Stage 5: Research impact analysis
Maps to WIPO WKC duty (g): "Assist in collecting and analyzing citation,
bibliometric, altmetric, and other research impact data, where applicable."

Analyzes citation trends over time and identifies top-cited works and
subjects, the kind of bibliometric summary a WKC analyst would report to
stakeholders.
"""

import sqlite3
import pandas as pd
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "library.db"


def load_clean() -> pd.DataFrame:
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql("SELECT * FROM clean_records", conn)
    conn.close()
    return df


def citation_trend(df: pd.DataFrame) -> pd.DataFrame:
    """Average and total citations per publication year."""
    trend = df.groupby("date").agg(
        total_citations=("citation_count", "sum"),
        avg_citations=("citation_count", "mean"),
        record_count=("record_id", "count"),
    ).reset_index()
    return trend


def top_cited(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    return df.sort_values("citation_count", ascending=False).head(n)[
        ["title", "creator", "subject", "citation_count", "date"]
    ]


def subject_impact_ranking(df: pd.DataFrame) -> pd.DataFrame:
    ranking = df.groupby("subject").agg(
        total_citations=("citation_count", "sum"),
        record_count=("record_id", "count"),
    ).reset_index()
    ranking["citations_per_record"] = (ranking["total_citations"] / ranking["record_count"]).round(2)
    return ranking.sort_values("total_citations", ascending=False)


if __name__ == "__main__":
    df = load_clean()
    print("Citation trend by year:")
    print(citation_trend(df))
    print("\nTop cited works:")
    print(top_cited(df))
    print("\nSubject impact ranking:")
    print(subject_impact_ranking(df))
