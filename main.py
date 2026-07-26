"""
Runs the full pipeline end to end:
ingestion -> metadata management -> information retrieval index ->
knowledge management KPIs -> impact analysis -> PDF report

Usage: python main.py
Then separately: streamlit run dashboard/app.py
"""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent / "src"))

from ingestion import fetch_from_openalex, save_to_db
from metadata_management import load_raw, normalize, save_clean
from information_retrieval import build_index, search
from knowledge_management import load_clean, compute_kpis, save_kpis
from report_generator import build_report


def run_pipeline(topic: str = "intellectual property"):
    print("Stage 1: ingesting data from OpenAlex...")
    raw = fetch_from_openalex(topic=topic, pages=2)
    save_to_db(raw)

    print("\nStage 2: cleaning and standardizing metadata...")
    raw_loaded = load_raw()
    clean = normalize(raw_loaded)
    save_clean(clean)

    print("\nStage 3: building semantic search index...")
    build_index()
    demo_results = search("patent statistics developing countries", n_results=3)
    print("Sample search results:")
    for doc in demo_results["documents"][0]:
        print(" -", doc)

    print("\nStage 4: computing knowledge management KPIs...")
    df = load_clean()
    kpis = compute_kpis(df)
    save_kpis(kpis)

    print("\nStage 5 + 6: generating stakeholder report...")
    build_report()

    print("\nPipeline complete. Run 'streamlit run dashboard/app.py' for the live dashboard.")


if __name__ == "__main__":
    run_pipeline()
