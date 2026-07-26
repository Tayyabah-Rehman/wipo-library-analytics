"""
Stage 6: Data visualization
Maps to the "data visualization" desirable skill and duty (f):
"Prepare reports, presentations, and briefing materials summarizing
analytical findings for internal stakeholders."

Run with: streamlit run dashboard/app.py
"""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent / "src"))

import streamlit as st
import pandas as pd
import plotly.express as px
from knowledge_management import load_clean, compute_kpis
from impact_analysis import citation_trend, top_cited, subject_impact_ranking

st.set_page_config(page_title="Library & Research Impact Analytics", layout="wide")
st.title("Library and research impact analytics dashboard")
st.caption("Prototype built for the WIPO Knowledge Center fellowship application")

df = load_clean()
kpis = compute_kpis(df)

col1, col2, col3 = st.columns(3)
col1.metric("Total records", len(df))
col2.metric("Open access ratio", f"{kpis['open_access_ratio'] * 100:.1f}%")
col3.metric("Subjects covered", df["subject"].nunique())

st.subheader("Collection growth over time")
growth = kpis["collection_growth"]
st.plotly_chart(px.bar(growth, x="date", y="new_records"), use_container_width=True)

st.subheader("Citation trend by year")
trend = citation_trend(df)
st.plotly_chart(px.line(trend, x="date", y="avg_citations", markers=True), use_container_width=True)

st.subheader("Subject coverage")
coverage = kpis["subject_coverage"].sort_values("record_count", ascending=False)
top_n = 8
top_coverage = coverage.head(top_n).copy()
other_count = coverage["record_count"].iloc[top_n:].sum()
if other_count > 0:
    other_row = pd.DataFrame([{"subject": "Other", "record_count": other_count}])
    top_coverage = pd.concat([top_coverage, other_row], ignore_index=True)
st.plotly_chart(
    px.bar(top_coverage.sort_values("record_count"), x="record_count", y="subject", orientation="h"),
    use_container_width=True,
)

st.subheader("Citation count distribution")
st.plotly_chart(px.histogram(df, x="citation_count", nbins=30), use_container_width=True)

st.subheader("Citations vs publication year")
st.plotly_chart(
    px.scatter(df, x="date", y="citation_count", color="subject", hover_data=["title"]),
    use_container_width=True,
)

st.subheader("Citation spread by top subjects")
top_subjects = df["subject"].value_counts().head(6).index
box_df = df[df["subject"].isin(top_subjects)]
st.plotly_chart(px.box(box_df, x="subject", y="citation_count"), use_container_width=True)

st.subheader("Top cited works")
st.dataframe(top_cited(df), use_container_width=True)

st.subheader("Subject impact ranking")
st.dataframe(subject_impact_ranking(df), use_container_width=True)
