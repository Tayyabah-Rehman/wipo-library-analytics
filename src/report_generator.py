"""
Stage 6b: Automated reporting
Maps to duty (f): "Prepare reports, presentations, and briefing materials
summarizing analytical findings for internal stakeholders."

Generates a one-page PDF briefing summarizing KPIs and impact findings,
the kind of artifact a WKC analyst would circulate to stakeholders.
"""

from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors

from knowledge_management import load_clean, compute_kpis
from impact_analysis import top_cited, subject_impact_ranking

OUTPUT_PATH = Path(__file__).resolve().parent.parent / "reports" / "library_briefing.pdf"


def build_report():
    df = load_clean()
    kpis = compute_kpis(df)
    top = top_cited(df, n=5)
    ranking = subject_impact_ranking(df).head(5)

    styles = getSampleStyleSheet()
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(str(OUTPUT_PATH), pagesize=A4)
    story = []

    story.append(Paragraph("Library and research impact briefing", styles["Title"]))
    story.append(Spacer(1, 12))
    story.append(Paragraph(
        f"Total records analyzed: {len(df)} | "
        f"Open access ratio: {kpis['open_access_ratio'] * 100:.1f}% | "
        f"Subjects covered: {df['subject'].nunique()}",
        styles["Normal"]
    ))
    story.append(Spacer(1, 16))

    story.append(Paragraph("Top cited works", styles["Heading2"]))
    top_table_data = [["Title", "Subject", "Citations"]] + [
        [row.title[:50], row.subject[:25], str(row.citation_count)]
        for row in top.itertuples()
    ]
    t1 = Table(top_table_data, colWidths=[9 * cm, 5 * cm, 2.5 * cm])
    t1.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0C447C")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
    ]))
    story.append(t1)
    story.append(Spacer(1, 16))

    story.append(Paragraph("Subject impact ranking", styles["Heading2"]))
    rank_table_data = [["Subject", "Total citations", "Records", "Citations/record"]] + [
        [row.subject[:30], str(row.total_citations), str(row.record_count), str(row.citations_per_record)]
        for row in ranking.itertuples()
    ]
    t2 = Table(rank_table_data, colWidths=[7 * cm, 3 * cm, 2.5 * cm, 3.5 * cm])
    t2.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0F6E56")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
    ]))
    story.append(t2)

    doc.build(story)
    print(f"Report written to {OUTPUT_PATH}")


if __name__ == "__main__":
    build_report()
