"""
Builds a PDF energy report: summary stats, daily usage table, and insights.
"""
import io
from datetime import datetime, timedelta

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
)
from sqlalchemy.orm import Session

from insights import build_insights, _daily_kwh, ENERGY_RATE_PER_KWH


def build_pdf_report(db: Session) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, topMargin=0.6 * inch)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "TitleStyle", parent=styles["Title"], textColor=colors.HexColor("#0f172a")
    )
    elements = [
        Paragraph("Smart Energy Monitoring Report", title_style),
        Paragraph(datetime.utcnow().strftime("Generated %B %d, %Y at %H:%M UTC"), styles["Normal"]),
        Spacer(1, 0.3 * inch),
    ]

    # Last 7 days usage table
    now = datetime.utcnow()
    rows = [["Date", "Usage (kWh)", "Est. Cost ($)"]]
    total_kwh = 0.0
    for i in range(6, -1, -1):
        day_start = (now - timedelta(days=i)).replace(hour=0, minute=0, second=0, microsecond=0)
        day_end = day_start + timedelta(days=1)
        kwh = _daily_kwh(db, day_start, day_end)
        total_kwh += kwh
        rows.append([day_start.strftime("%a, %b %d"), f"{kwh:.2f}", f"{kwh * ENERGY_RATE_PER_KWH:.2f}"])

    elements.append(Paragraph("Last 7 Days Usage", styles["Heading2"]))
    table = Table(rows, colWidths=[2.2 * inch, 2 * inch, 2 * inch])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f172a")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f1f5f9")]),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
        ("ALIGN", (1, 0), (-1, -1), "CENTER"),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
    ]))
    elements.append(table)
    elements.append(Spacer(1, 0.15 * inch))
    elements.append(Paragraph(
        f"7-day total: {total_kwh:.2f} kWh &nbsp;|&nbsp; Est. cost: ${total_kwh * ENERGY_RATE_PER_KWH:.2f}",
        styles["Normal"]
    ))
    elements.append(Spacer(1, 0.3 * inch))

    elements.append(Paragraph("AI Insights", styles["Heading2"]))
    for insight in build_insights(db):
        bullet = f"&bull; {insight['message']}"
        elements.append(Paragraph(bullet, styles["Normal"]))
        elements.append(Spacer(1, 0.08 * inch))

    doc.build(elements)
    buffer.seek(0)
    return buffer.read()
