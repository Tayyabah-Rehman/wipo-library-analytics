# Library and Research Impact Analytics System

A working prototype built for the **WIPO Knowledge Center (WKC) Fellowship 2026**
application (Fellowship 26229-FEL), demonstrating the data collection, metadata,
retrieval, KPI, bibliometric, and reporting workflow described in the job
description's duties and responsibilities section.

## Why this project

The fellowship's essential requirements center on library/knowledge-management
experience. This project doesn't fake that experience — it demonstrates the
underlying data and analytical competencies the role actually requires, using
the same workflow the WKC team runs internally: collect data, clean it,
make it findable, track KPIs, measure research impact, report it.

## Duty-to-module mapping

| JD duty | Description | Project module |
|---|---|---|
| (a) | Collect, validate, and manage library/resource data | `src/ingestion.py`, `src/metadata_management.py` |
| (b) | Gather and monitor usage statistics | `src/ingestion.py` |
| (c) | Produce statistical reports | `src/report_generator.py` |
| (d) | Analyze trends in resource usage | `src/knowledge_management.py` (collection growth) |
| (e) | Develop and maintain KPIs | `src/knowledge_management.py` |
| (f) | Prepare reports/briefings for stakeholders | `src/report_generator.py`, `dashboard/app.py` |
| (g) | Citation, bibliometric, altmetric analysis | `src/impact_analysis.py` |
| Discoverability/accessibility | Improve findability of resources | `src/information_retrieval.py` (semantic search) |

## Architecture

```
Data ingestion → Metadata management → Information retrieval index
      → Knowledge management (KPIs) → Research impact analysis
      → Visualization + automated reporting
```

Each stage reads from / writes to a local SQLite database (`data/library.db`)
so the pipeline is fully reproducible and inspectable at every step.

## Setup

```bash
pip install -r requirements.txt
```

## Run the full pipeline

```bash
python main.py
```

This ingests ~200 real records from the OpenAlex API (topic: intellectual
property, swap for any topic in `main.py`), cleans them, builds a semantic
search index, computes KPIs, and generates a PDF briefing at
`reports/library_briefing.pdf`.

## Run the dashboard

```bash
streamlit run dashboard/app.py
```

## Try semantic search directly

```bash
python -c "from src.information_retrieval import search; print(search('patent statistics developing countries'))"
```

## Project structure

```
wipo-library-analytics/
├── main.py                       # orchestrates the full pipeline
├── requirements.txt
├── src/
│   ├── ingestion.py               # duty (a), (b)
│   ├── metadata_management.py     # duty (a)
│   ├── information_retrieval.py   # discoverability
│   ├── knowledge_management.py    # duty (d), (e)
│   ├── impact_analysis.py         # duty (g)
│   └── report_generator.py        # duty (c), (f)
├── dashboard/
│   └── app.py                     # duty (f) — live visualization
├── data/                          # SQLite DB + Chroma index (generated)
└── reports/                       # generated PDF briefings
```

## Notes for reviewers

This uses OpenAlex as a stand-in for a real library/repository data source
(WKC's actual platforms, institutional repository, or discovery layer).
Swap `src/ingestion.py`'s data source for any OAI-PMH feed, DSpace API, or
CSV export from an integrated library system — the rest of the pipeline is
source-agnostic.
