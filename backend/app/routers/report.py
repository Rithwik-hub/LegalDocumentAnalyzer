import io
import json
import tempfile
from datetime import datetime
from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import StreamingResponse

router = APIRouter()

# Store analysis results for report generation (populated by analyze routes)
analysis_cache = {}


def cache_analysis(doc_id: str, data: dict):
    """Called by analyze routes to cache results for report generation."""
    analysis_cache[doc_id] = data


@router.get("/report/{doc_id}")
async def generate_report(doc_id: str, format: str = Query("json", enum=["json", "pdf"])):
    """Generate a downloadable risk report."""
    if doc_id not in analysis_cache:
        raise HTTPException(
            status_code=404,
            detail="No analysis found for this document. Run analysis first."
        )

    data = analysis_cache[doc_id]

    if format == "json":
        content = json.dumps(data, indent=2, default=str)
        return StreamingResponse(
            io.BytesIO(content.encode()),
            media_type="application/json",
            headers={"Content-Disposition": f'attachment; filename="risk_report_{doc_id[:8]}.json"'}
        )

    # PDF generation using reportlab (if available)
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.lib import colors
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
        from reportlab.lib.units import inch
    except ImportError:
        # Fallback: return JSON with a note
        content = json.dumps(data, indent=2, default=str)
        return StreamingResponse(
            io.BytesIO(content.encode()),
            media_type="application/json",
            headers={"Content-Disposition": f'attachment; filename="risk_report_{doc_id[:8]}.json"'}
        )

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, topMargin=0.75*inch, bottomMargin=0.75*inch)
    styles = getSampleStyleSheet()
    story = []

    # Title
    title_style = ParagraphStyle('Title', parent=styles['Title'], fontSize=18, spaceAfter=20)
    story.append(Paragraph("Legal Document Risk Analysis Report", title_style))
    story.append(Paragraph(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}", styles['Normal']))
    story.append(Spacer(1, 20))

    # Summary
    summary = data.get("summary", {})
    story.append(Paragraph("Executive Summary", styles['Heading2']))
    story.append(Paragraph(f"Overall Risk Score: {data.get('overall_risk_score', 'N/A')}/100", styles['Normal']))
    story.append(Paragraph(f"Total Paragraphs Analyzed: {summary.get('total_paragraphs', 0)}", styles['Normal']))
    story.append(Paragraph(f"Risky Paragraphs Found: {summary.get('risky_paragraphs', 0)}", styles['Normal']))
    story.append(Spacer(1, 12))

    # Severity breakdown
    sev = summary.get("severity_breakdown", {})
    if sev:
        story.append(Paragraph("Risk Severity Distribution", styles['Heading3']))
        sev_data = [["Severity", "Count"]] + [[k.capitalize(), str(v)] for k, v in sev.items()]
        t = Table(sev_data, colWidths=[2*inch, 1.5*inch])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
        ]))
        story.append(t)
        story.append(Spacer(1, 12))

    # Party analysis
    parties = data.get("parties", {})
    if parties.get("party_a"):
        story.append(Paragraph("Party Risk Analysis", styles['Heading2']))
        for key in ["party_a", "party_b"]:
            party = parties[key]
            story.append(Paragraph(
                f"{party['name']} ({party.get('role', '')}): Risk Score {party.get('risk_score', 'N/A')}",
                styles['Normal']
            ))
        if parties.get("imbalance_score") is not None:
            story.append(Paragraph(f"Imbalance Score: {parties['imbalance_score']}", styles['Normal']))
            story.append(Paragraph(f"{parties.get('imbalance_description', '')}", styles['Normal']))
        story.append(Spacer(1, 12))

    # Top risky clauses
    paragraphs = data.get("paragraphs", [])
    risky = [p for p in paragraphs if p.get("category") != "no_risk"]
    risky.sort(key=lambda x: {"critical": 0, "high": 1, "medium": 2, "low": 3}.get(x.get("severity", "low"), 4))

    if risky:
        story.append(Paragraph("Top Risk Clauses", styles['Heading2']))
        for i, clause in enumerate(risky[:10]):
            text_preview = clause.get("text", "")[:200] + ("..." if len(clause.get("text", "")) > 200 else "")
            story.append(Paragraph(
                f"<b>[{clause.get('severity', '').upper()}]</b> {clause.get('category', 'unknown').replace('_', ' ').title()}",
                styles['Normal']
            ))
            story.append(Paragraph(f"<i>{text_preview}</i>", styles['Normal']))
            if clause.get("mitigation_suggestions"):
                story.append(Paragraph(f"Suggestion: {clause['mitigation_suggestions'][0].get('suggestion', '')[:150]}", styles['Normal']))
            story.append(Spacer(1, 8))

    # Timeline events
    timeline = data.get("timeline", {})
    events = timeline.get("events", [])
    if events:
        story.append(Paragraph("Timeline Events", styles['Heading2']))
        for evt in events:
            story.append(Paragraph(
                f"- {evt.get('type', 'event').replace('_', ' ').title()}: {evt.get('description', '')}",
                styles['Normal']
            ))
        story.append(Spacer(1, 12))

    doc.build(story)
    buffer.seek(0)

    return StreamingResponse(
        buffer,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="risk_report_{doc_id[:8]}.pdf"'}
    )
