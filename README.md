# Library and Research Impact Analytics System

![Python](https://img.shields.io/badge/Python-3.10-blue?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?logo=streamlit&logoColor=white)
![ChromaDB](https://img.shields.io/badge/ChromaDB-Semantic%20Search-6E56CF)
![License](https://img.shields.io/badge/License-MIT-green)
![Status](https://img.shields.io/badge/Status-Prototype-yellow)

A working data pipeline and analytics dashboard that mirrors the core
workflow of a library / knowledge-management operation: collecting
resource data, cleaning and standardizing metadata, making records
discoverable through semantic search, tracking service KPIs, measuring
research impact, and reporting findings to stakeholders.

Built as a technical portfolio piece for the **WIPO Knowledge Center (WKC)
Fellowship 2026** application, to demonstrate the data and analytical
competencies described in the fellowship's duties and responsibilities.

---

## Overview

| | |
|---|---|
| **Data source** | [OpenAlex API](https://openalex.org/) — open bibliometric and scholarly work data |
| **Pipeline** | Python, SQLite, pandas |
| **Search** | Semantic search via ChromaDB + sentence embeddings |
| **Dashboard** | Streamlit + Plotly |
| **Reporting** | Auto-generated PDF briefings via ReportLab |

## Features

- **Automated data ingestion** from a live public research-data API
- **Metadata normalization** into a Dublin Core–inspired schema
- **Semantic (meaning-based) search** over the collection, not just keyword matching
- **KPI tracking**: collection growth, open access ratio, subject coverage, citation impact
- **Bibliometric / research impact analysis**: citation trends, top-cited works, subject rankings
- **Interactive dashboard** with six chart types (bar, line, pie/bar breakdown, histogram, scatter, box plot)
- **Automated PDF briefings** generated on every pipeline run, ready to share with stakeholders

## Sample output

Two generated reports are included in [`reports/`](reports/):

- [`library_briefing.pdf`](reports/library_briefing.pdf) — the auto-generated stakeholder PDF, produced by `src/report_generator.py` on every pipeline run
- [`dashboard.pdf`](reports/dashboard.pdf) — a static export of the live Streamlit dashboard, included for quick preview; run the dashboard locally (see below) for the full interactive version

## How this maps to the WKC fellowship duties

| Duty | Description | Implementation |
|---|---|---|
| (a) | Collect, validate, and manage library/resource data | `src/ingestion.py`, `src/metadata_management.py` |
| (b) | Gather and monitor usage statistics | `src/ingestion.py` |
| (c) | Produce statistical reports | `src/report_generator.py` |
| (d) | Analyze trends in resource usage | `src/knowledge_management.py` |
| (e) | Develop and maintain KPIs | `src/knowledge_management.py` |
| (f) | Prepare reports/briefings for stakeholders | `src/report_generator.py`, `dashboard/app.py` |
| (g) | Citation, bibliometric, and altmetric analysis | `src/impact_analysis.py` |
| — | Discoverability and accessibility of resources | `src/information_retrieval.py` (semantic search) |

## Architecture

```
Data ingestion  →  Metadata management  →  Information retrieval index
      ↓                                              ↓
Knowledge management (KPIs)  →  Research impact analysis
      ↓
Visualization + automated reporting
```

Every stage reads from and writes to a local SQLite database
(`data/library.db`), so the full pipeline is reproducible and each
intermediate step can be inspected independently.

## Project structure

```
wipo-library-analytics/
├── main.py                        # orchestrates the full pipeline
├── requirements.txt
├── src/
│   ├── ingestion.py                # duty (a), (b) — data collection
│   ├── metadata_management.py      # duty (a) — schema normalization
│   ├── information_retrieval.py    # semantic search / discoverability
│   ├── knowledge_management.py     # duty (d), (e) — KPIs
│   ├── impact_analysis.py          # duty (g) — bibliometrics
│   └── report_generator.py         # duty (c), (f) — PDF reporting
├── dashboard/
│   └── app.py                      # duty (f) — interactive visualization
├── data/                           # SQLite DB + search index (generated)
└── reports/                        # generated PDF reports
```

## Getting started

**1. Install dependencies**
```bash
pip install -r requirements.txt
```

**2. Run the full pipeline**
```bash
python main.py
```
This ingests ~200 real records from OpenAlex (default topic: intellectual
property — configurable in `main.py`), cleans and standardizes the
metadata, builds a semantic search index, computes KPIs, and generates
a PDF briefing at `reports/library_briefing.pdf`.

**3. Launch the interactive dashboard**
```bash
streamlit run dashboard/app.py
```

**4. Try semantic search directly**
```bash
python -c "from src.information_retrieval import search; print(search('patent statistics developing countries'))"
```

## Design notes

OpenAlex is used here as a stand-in for a real library or institutional
repository data source. The ingestion layer (`src/ingestion.py`) is
intentionally isolated from the rest of the pipeline — swapping in a
real OAI-PMH feed, DSpace API, or an integrated library system export
requires changes only in that one module; metadata management,
retrieval, KPIs, and reporting are all source-agnostic.

## Tech stack

Python · pandas · SQLite · ChromaDB · sentence-transformers · Streamlit · Plotly · ReportLab

## Author

**Tayyabah Rehman**
MPhil Artificial Intelligence, University of the Punjab, Lahore
[GitHub](https://github.com/Tayyabah-Rehman) · tayyabahrehman789@gmail.com

## License

This project is licensed under the MIT License — see [LICENSE](LICENSE) for details.
