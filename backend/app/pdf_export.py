"""Clean academic PDF generator for Fusion Pulse daily highlight briefings."""

from __future__ import annotations

import io
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import HRFlowable, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from app.models import Paper


def generate_briefing_pdf(
    briefing_date: str,
    highlights: list[Paper],
    field_scan: list[Paper],
    highlights_fallback_used: bool = False,
) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        leftMargin=0.7 * inch,
        rightMargin=0.7 * inch,
        topMargin=0.7 * inch,
        bottomMargin=0.7 * inch,
        title=f"Fusion Pulse Morning Briefing — {briefing_date}",
        author="Fusion Pulse",
    )

    styles = getSampleStyleSheet()
    ink = colors.HexColor("#0f172a")
    muted = colors.HexColor("#475569")
    accent = colors.HexColor("#0284c7")
    border = colors.HexColor("#cbd5e1")
    panel = colors.HexColor("#f8fafc")

    title_style = ParagraphStyle(
        "FPTitle",
        parent=styles["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=20,
        leading=24,
        textColor=ink,
        spaceAfter=4,
    )
    subtitle_style = ParagraphStyle(
        "FPSubtitle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9.5,
        leading=13,
        textColor=muted,
        spaceAfter=14,
    )
    section_style = ParagraphStyle(
        "FPSection",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=12.5,
        leading=16,
        textColor=accent,
        spaceBefore=10,
        spaceAfter=8,
    )
    headline_style = ParagraphStyle(
        "FPHeadline",
        parent=styles["Heading3"],
        fontName="Helvetica-Bold",
        fontSize=11,
        leading=14.5,
        textColor=ink,
        spaceAfter=3,
    )
    meta_style = ParagraphStyle(
        "FPMeta",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=8.5,
        leading=11.5,
        textColor=muted,
        spaceAfter=5,
    )
    body_style = ParagraphStyle(
        "FPBody",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9.5,
        leading=13.5,
        textColor=ink,
        spaceAfter=6,
    )
    label_style = ParagraphStyle(
        "FPLabel",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=8.5,
        leading=11,
        textColor=muted,
        spaceAfter=2,
    )

    story = []
    story.append(Paragraph("FUSION PULSE — Morning Briefing", title_style))
    total_papers = len(highlights) + len(field_scan)
    story.append(
        Paragraph(
            f"Briefing Date: <b>{escape(briefing_date)}</b> &nbsp;|&nbsp; "
            f"Significant Advancements: <b>{len(highlights)}</b> &nbsp;|&nbsp; "
            f"Total Papers Triaged: <b>{total_papers}</b>",
            subtitle_style,
        )
    )
    story.append(HRFlowable(width="100%", thickness=1, color=border, spaceAfter=10))

    section_heading = (
        "SECTION 1 — TOP RANKED PAPERS (NO SCORE ≥ 8 HIGHLIGHTS)"
        if highlights_fallback_used
        else "SECTION 1 — SIGNIFICANT ADVANCEMENTS (HIGHLIGHTS)"
    )
    story.append(Paragraph(section_heading, section_style))

    if not highlights:
        story.append(Paragraph("No papers available for this briefing date.", body_style))
    else:
        for idx, paper in enumerate(highlights, start=1):
            cats = ", ".join(paper.categories or [])
            codes = ", ".join(paper.codes_or_devices or [])
            authors = ", ".join((paper.authors or [])[:4])
            if len(paper.authors or []) > 4:
                authors += " et al."

            story.append(
                Paragraph(
                    f"[{paper.significance_score}/10] {idx}. {escape(paper.headline or paper.title)}",
                    headline_style,
                )
            )
            meta_line = (
                f"<b>{escape(paper.source_journal)}</b> · {escape(authors)} · "
                f"Categories: {escape(cats)}"
            )
            if codes:
                meta_line += f" · Codes/Devices: <b>{escape(codes)}</b>"
            story.append(Paragraph(meta_line, meta_style))

            story.append(Paragraph(f"<i>Original Title:</i> {escape(paper.title)}", meta_style))
            if paper.executive_summary:
                story.append(Paragraph("EXECUTIVE OVERVIEW (DOE OFFICE OF SCIENCE BRIEFING)", label_style))
                story.append(Paragraph(escape(paper.executive_summary), body_style))
            story.append(Paragraph("WHY IT MATTERS", label_style))
            story.append(Paragraph(escape(paper.why_it_matters or ""), body_style))
            story.append(Paragraph("TECHNICAL SUMMARY", label_style))
            story.append(Paragraph(escape(paper.technical_summary or ""), body_style))
            story.append(
                Paragraph(
                    f'<font color="#0284c7">Link: {escape(paper.url)}</font>',
                    meta_style,
                )
            )
            story.append(Spacer(1, 6))
            story.append(HRFlowable(width="100%", thickness=0.5, color=border, spaceAfter=10))

    if field_scan:
        story.append(Paragraph("SECTION 2 — FIELD SCAN SUMMARY", section_style))
        table_data = [["Score", "Source", "Title & Categories"]]
        for paper in field_scan:
            cats = ", ".join(paper.categories or [])
            exec_snippet = (
                f"<br/><font size='8' color='#1e293b'>{escape(paper.executive_summary)}</font>"
                if paper.executive_summary
                else ""
            )
            title_cell = Paragraph(
                f"<b>{escape(paper.title)}</b><br/>"
                f"<font size='8' color='#475569'>{escape(cats)}</font>{exec_snippet}",
                meta_style,
            )
            table_data.append([f"{paper.significance_score}/10", escape(paper.source_journal), title_cell])

        table = Table(table_data, colWidths=[0.65 * inch, 1.55 * inch, 4.9 * inch], repeatRows=1)
        table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), panel),
                    ("TEXTCOLOR", (0, 0), (-1, 0), ink),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, -1), 8.5),
                    ("GRID", (0, 0), (-1, -1), 0.4, border),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("TOPPADDING", (0, 0), (-1, -1), 5),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ]
            )
        )
        story.append(table)

    doc.build(story)
    return buffer.getvalue()
