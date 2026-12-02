from __future__ import annotations

import csv
import io
from pathlib import Path
from xml.sax.saxutils import escape

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak,
    KeepTogether,
)


def build_pdf_report(report_paths, source_data=None) -> bytes:
    """Build a read-only PDF compilation of available reports and dataset summaries."""
    output = io.BytesIO()
    doc = SimpleDocTemplate(
        output, pagesize=A4, rightMargin=17 * mm, leftMargin=17 * mm,
        topMargin=18 * mm, bottomMargin=18 * mm,
        title="UniData Guardian - Reports",
        author="UniData Guardian",
    )
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="ReportBody", parent=styles["BodyText"], fontName="Helvetica",
        fontSize=8.5, leading=11, spaceAfter=4, wordWrap="CJK",
    ))
    styles.add(ParagraphStyle(
        name="SmallCell", parent=styles["BodyText"], fontSize=7,
        leading=8.5, wordWrap="CJK",
    ))
    story = [
        Paragraph("UniData Guardian", styles["Title"]),
        Paragraph("Consolidated Data Quality and Migration Readiness Reports", styles["Heading2"]),
        Paragraph("Generated from reports currently available in the local prototype. This document is informational and does not modify source data or perform migration.", styles["ReportBody"]),
        Spacer(1, 8),
    ]

    for label, path, kind in report_paths:
        path = Path(path)
        if not path.is_file():
            continue
        story.append(Paragraph(escape(str(label)), styles["Heading2"]))
        if kind == "csv":
            try:
                frame = pd.read_csv(path).fillna("")
                if frame.empty:
                    story.append(Paragraph("No report rows are available.", styles["ReportBody"]))
                else:
                    # Keep wide reports readable and prevent a very large PDF.
                    frame = frame.iloc[:250, :12]
                    data = [[Paragraph(escape(str(c)), styles["SmallCell"]) for c in frame.columns]]
                    for row in frame.astype(str).itertuples(index=False, name=None):
                        data.append([Paragraph(escape(value[:500]), styles["SmallCell"]) for value in row])
                    table = Table(data, repeatRows=1, hAlign="LEFT")
                    table.setStyle(TableStyle([
                        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#302849")),
                        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#B8B0C8")),
                        ("VALIGN", (0, 0), (-1, -1), "TOP"),
                        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F4F1F8")]),
                        ("LEFTPADDING", (0, 0), (-1, -1), 4),
                        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                    ]))
                    story.append(table)
                    if len(pd.read_csv(path)) > 250:
                        story.append(Paragraph("PDF table limited to the first 250 rows.", styles["Italic"]))
            except Exception as exc:
                story.append(Paragraph("Could not render CSV report: " + escape(str(exc)), styles["ReportBody"]))
        else:
            text = path.read_text(encoding="utf-8", errors="replace")
            for line in text.splitlines():
                line = line.strip()
                if line:
                    story.append(Paragraph(escape(line), styles["ReportBody"]))
        story.append(Spacer(1, 8))

    if source_data:
        story.append(Paragraph("Loaded Dataset Summary", styles["Heading2"]))
        summary = [["Dataset", "Records", "Columns"]]
        for name, frame in source_data.items():
            summary.append([str(name), str(len(frame)), str(len(frame.columns))])
        table = Table(summary, repeatRows=1, hAlign="LEFT")
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#302849")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ]))
        story.append(table)

    def footer(canvas, document):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.grey)
        canvas.drawString(17 * mm, 10 * mm, "UniData Guardian | Academic Prototype")
        canvas.drawRightString(A4[0] - 17 * mm, 10 * mm, f"Page {document.page}")
        canvas.restoreState()

    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    return output.getvalue()
