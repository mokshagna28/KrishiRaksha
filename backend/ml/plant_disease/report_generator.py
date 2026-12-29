"""
KrishiRaksha AI - Plant Disease & Treatment PDF Report Generator
Uses ReportLab (already installed in project dependencies) to generate
a clean, farmer-friendly, review-ready PDF report containing the captured
plant photo, genuine AI model output, severity estimate, verified treatment
and safety precautions, and recovery advisory.
"""

import io
import os
import json
from typing import Any, Dict, Optional

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image as RLImage, HRFlowable
)

from backend.app.config import settings


def _esc(text: Any) -> str:
    if text is None:
        return "—"
    s = str(text)
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def generate_disease_report_pdf(
    scan: Any,
    farmer_name: Optional[str] = None,
    image_path: Optional[str] = None,
) -> bytes:
    """Build and return PDF bytes for a PlantDiseaseScan ORM record."""
    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=A4,
        leftMargin=16 * mm,
        rightMargin=16 * mm,
        topMargin=14 * mm,
        bottomMargin=14 * mm,
        title=f"KrishiRaksha Plant Disease Report #{scan.id}",
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "KRTitle", parent=styles["Heading1"],
        fontSize=13, leading=16, textColor=colors.HexColor("#064e3b"), spaceAfter=4
    )
    subtitle_style = ParagraphStyle(
        "KRSubtitle", parent=styles["Normal"],
        fontSize=8.5, leading=11, textColor=colors.HexColor("#475569"), spaceAfter=8
    )
    section_style = ParagraphStyle(
        "KRSection", parent=styles["Heading2"],
        fontSize=10.5, leading=13, textColor=colors.HexColor("#0f172a"),
        spaceBefore=10, spaceAfter=4, borderPadding=2
    )
    body_style = ParagraphStyle(
        "KRBody", parent=styles["Normal"],
        fontSize=8.5, leading=12, textColor=colors.HexColor("#1e293b")
    )
    small_muted = ParagraphStyle(
        "KRSmall", parent=styles["Normal"],
        fontSize=7.5, leading=10, textColor=colors.HexColor("#64748b")
    )

    story = []

    # Header
    story.append(Paragraph(f"<b>{_esc(settings.PROJECT_TITLE)}</b>", title_style))
    story.append(Paragraph(
        f"<b>AI Plant Disease Detection &amp; Crop Recovery Report</b> &nbsp;|&nbsp; "
        f"Report ID: #{scan.id} &nbsp;|&nbsp; "
        f"Generated: {scan.created_at.strftime('%Y-%m-%d %H:%M UTC') if scan.created_at else 'N/A'}",
        subtitle_style
    ))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#10b981"), spaceAfter=8))

    # Parse JSON fields
    treatment: Dict[str, Any] = json.loads(scan.treatment_json) if scan.treatment_json else {}
    recovery: Dict[str, Any] = json.loads(scan.recovery_json) if scan.recovery_json else {}
    symptoms = json.loads(scan.visible_symptoms_json) if scan.visible_symptoms_json else []
    top_preds = json.loads(scan.top_predictions_json) if scan.top_predictions_json else []

    # Top Summary Grid (Image + Key Detection Results)
    img_cell = Paragraph("<i>Image preview not available</i>", small_muted)
    if image_path and os.path.isfile(image_path):
        try:
            rl_img = RLImage(image_path)
            max_w, max_h = 2.1 * inch, 2.1 * inch
            iw, ih = rl_img.imageWidth, rl_img.imageHeight
            if iw and ih:
                scale = min(max_w / iw, max_h / ih)
                rl_img.drawWidth = iw * scale
                rl_img.drawHeight = ih * scale
                img_cell = rl_img
        except Exception:
            pass

    status_color = "#059669" if scan.health_status == "HEALTHY" else (
        "#dc2626" if scan.health_status == "INFECTED" else "#d97706"
    )
    info_lines = [
        f"<b>Farmer:</b> {_esc(farmer_name or 'Walk-in / Unlinked Scan')}",
        f"<b>Crop / Growth Stage:</b> {_esc(scan.crop_name)} / {_esc(scan.growth_stage)}",
        f"<b>Affected Part:</b> {_esc(scan.plant_part)}",
        f"<b>Location:</b> {_esc(scan.location or 'Not provided')}",
        f"<b>Symptoms Note:</b> {_esc(scan.symptoms_note or 'None provided')}",
        "",
        f"<b>Health Status:</b> <font color='{status_color}'><b>{_esc(scan.health_status)}</b></font>",
        f"<b>Detected Disease:</b> <b>{_esc(scan.detected_disease)}</b>",
        f"<b>Model Confidence:</b> <b>{scan.confidence:.2f}%</b>",
        f"<b>Severity (Advisory):</b> <b>{_esc(scan.severity)}</b>",
    ]
    info_para = Paragraph("<br/>".join(info_lines), body_style)

    summary_table = Table([[img_cell, info_para]], colWidths=[2.3 * inch, 4.7 * inch])
    summary_table.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ALIGN", (0, 0), (0, 0), "CENTER"),
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f8fafc")),
        ("BOX", (0, 0), (-1, -1), 0.75, colors.HexColor("#cbd5e1")),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))
    story.append(summary_table)

    # AI Model Details & Top Predictions
    story.append(Paragraph("1. AI Model Inference Details", section_style))
    model_rows = [
        ["Model Used", _esc(scan.model_used)],
        ["Architecture", _esc(scan.model_architecture)],
        ["Raw Class Label", _esc(scan.raw_predicted_label)],
        ["Inference Time", f"{scan.inference_time_ms:.1f} ms" if scan.inference_time_ms else "N/A"],
    ]
    if top_preds:
        top_str = "; ".join(f"{p.get('display_name', p.get('label'))}: {p.get('confidence', 0):.1f}%" for p in top_preds[:3])
        model_rows.append(["Top Predictions", _esc(top_str)])
    t_model = Table(model_rows, colWidths=[1.7 * inch, 5.3 * inch])
    t_model.setStyle(TableStyle([
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#e2e8f0")),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cbd5e1")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(t_model)

    # Visible Symptoms
    if symptoms:
        story.append(Paragraph("2. Characteristic Visible Symptoms", section_style))
        for sym in symptoms:
            story.append(Paragraph(f"&bull; {_esc(sym)}", body_style))

    # Treatment & Pesticide Recommendation
    story.append(Paragraph("3. AI-Powered Treatment &amp; Pesticide Recommendation", section_style))
    treat_rows = [
        ["Detected Disease", _esc(treatment.get("detected_disease", scan.detected_disease))],
        ["Pathogen", _esc(treatment.get("pathogen", "—"))],
        ["Treatment Category", _esc(treatment.get("treatment_category", "—"))],
        ["Recommended Product", _esc(treatment.get("recommended_pesticide_or_fungicide", "—"))],
        ["Active Ingredient", _esc(treatment.get("active_ingredient", "—"))],
        ["Application Guidance", _esc(treatment.get("application_instructions", "—"))],
        ["Verified Reference", _esc(treatment.get("reference_source", "—"))],
    ]
    t_treat = Table(
        [[Paragraph(f"<b>{_esc(k)}</b>", body_style), Paragraph(v, body_style)] for k, v in treat_rows],
        colWidths=[1.7 * inch, 5.3 * inch],
    )
    t_treat.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#ecfdf5")),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#a7f3d0")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(t_treat)

    # Precautions, Non-Chemical, Prevention
    for heading, key in [
        ("4. Safety Precautions", "treatment_precautions"),
        ("5. Non-Chemical &amp; Cultural Control Methods", "non_chemical_control_methods"),
        ("6. Prevention Measures", "prevention_measures"),
        ("7. Follow-Up Monitoring Guidance", "follow_up_monitoring"),
    ]:
        items = treatment.get(key) or []
        if items:
            story.append(Paragraph(heading, section_style))
            for item in items:
                story.append(Paragraph(f"&bull; {_esc(item)}", body_style))

    # Recovery Outlook
    story.append(Paragraph("8. Expected Crop Recovery &amp; Health Status (Advisory Estimate)", section_style))
    story.append(Paragraph(f"<b>Outlook:</b> {_esc(recovery.get('recovery_outlook', '—'))}", body_style))
    if recovery.get("severity_method"):
        story.append(Paragraph(
            f"<b>Severity Assessment Method:</b> {_esc(recovery.get('severity_method'))}",
            small_muted
        ))
    for action in (recovery.get("recovery_actions") or []):
        story.append(Paragraph(f"&bull; {_esc(action)}", body_style))

    story.append(Spacer(1, 10))
    story.append(HRFlowable(width="100%", thickness=0.6, color=colors.HexColor("#94a3b8"), spaceAfter=4))
    story.append(Paragraph(
        "<b>Important Safety &amp; Scientific Disclaimer:</b> "
        "This report combines genuine ONNX image-classification output with published extension guidance "
        "(ICAR, IRRI, TNAU Agritech Portal, UC IPM). It is a decision-support tool, not a replacement for "
        "laboratory diagnosis or a certified agricultural extension officer. Always verify product registration "
        "and strictly follow the approved product label for dosage, water volume, and Pre-Harvest Interval (PHI). "
        "No chemical pesticides are recommended for healthy crops. Recovery outlook is an advisory estimate, "
        "not a guaranteed ML prediction.",
        small_muted,
    ))

    doc.build(story)
    return buf.getvalue()
