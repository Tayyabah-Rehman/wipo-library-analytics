"""
Stage 4: Knowledge management (KPIs)
Maps to WIPO WKC duty (e): "Assist in developing and maintaining key
performance indicators (KPIs) for library services and digital initiatives."

Computes a small set of KPIs over the cleaned metadata that a library/
knowledge center would actually track: collection growth, subject
coverage, open access ratio, and average citation impact per subject.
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


def compute_kpis(df: pd.DataFrame) -> dict:
    kpis = {}

    # Collection growth by year
    growth = df.groupby("date").size().reset_index(name="new_records")
    kpis["collection_growth"] = growth

    # Subject coverage (breadth of collection)
    coverage = df["subject"].value_counts().reset_index()
    coverage.columns = ["subject", "record_count"]
    kpis["subject_coverage"] = coverage

    # Open access ratio (accessibility KPI)
    oa_ratio = df["is_open_access"].mean()
    kpis["open_access_ratio"] = round(float(oa_ratio), 3)

    # Average citation impact per subject
    impact = df.groupby("subject")["citation_count"].mean().reset_index()
    impact.columns = ["subject", "avg_citation_count"]
    kpis["impact_by_subject"] = impact.sort_values("avg_citation_count", ascending=False)

    return kpis


def save_kpis(kpis: dict, table_prefix: str = "kpi") -> None:
    conn = sqlite3.connect(DB_PATH)
    for name, value in kpis.items():
        if isinstance(value, pd.DataFrame):
            value.to_sql(f"{table_prefix}_{name}", conn, if_exists="replace", index=False)
    conn.close()
    print("KPIs saved. Open access ratio:", kpis["open_access_ratio"])


if __name__ == "__main__":
    df = load_clean()
    kpis = compute_kpis(df)
    save_kpis(kpis)
    print(kpis["subject_coverage"].head())
