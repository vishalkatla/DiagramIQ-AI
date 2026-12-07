import os
import uuid
from datetime import datetime
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer


def _safe(text) -> str:
    """Escapes <, >, and & so ReportLab Paragraph tags never break."""
    if text is None:
        return ""
    return escape(str(text)).replace("\n", "<br/>")


def generate_study_notes_pdf(analysis: dict, output_folder: str) -> str:
    """
    Generates clean, teacher-style PDF study notes from the updated analysis structure.
    """
    os.makedirs(output_folder, exist_ok=True)
    pdf_filename = f"study_notes_{uuid.uuid4().hex[:10]}.pdf"
    pdf_path = os.path.join(output_folder, pdf_filename)

    doc = SimpleDocTemplate(
        pdf_path,
        pagesize=A4,
        rightMargin=0.65 * inch,
        leftMargin=0.65 * inch,
        topMargin=0.65 * inch,
        bottomMargin=0.65 * inch,
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "DiagramTitle",
        parent=styles["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=18,
        leading=22,
        textColor=colors.HexColor("#1E1B4B"),
        spaceAfter=6,
    )

    subtitle_style = ParagraphStyle(
        "DiagramSubtitle",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=10,
        textColor=colors.HexColor("#4F46E5"),
        spaceAfter=10,
    )

    section_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=13,
        leading=17,
        textColor=colors.HexColor("#312E81"),
        spaceBefore=12,
        spaceAfter=6,
    )

    subheading_style = ParagraphStyle(
        "SubHeading",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=11,
        leading=15,
        textColor=colors.HexColor("#0F172A"),
        spaceBefore=6,
        spaceAfter=3,
    )

    body_style = ParagraphStyle(
        "BodyTextCustom",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=10.5,
        leading=15,
        textColor=colors.HexColor("#1E293B"),
        spaceAfter=5,
    )

    bullet_style = ParagraphStyle(
        "BulletTextCustom",
        parent=body_style,
        leftIndent=14,
        spaceAfter=4,
    )

    story = []

    diagram_title = analysis.get("diagram_title", "Technical Diagram Study Notes")
    diagram_type = analysis.get("diagram_type", "Technical Diagram")
    clarity = analysis.get("image_clarity", "Mostly Clear")
    generated_at = datetime.now().strftime("%d %b %Y, %I:%M %p")

    story.append(Paragraph("DiagramIQ AI — Easy Study Notes", subtitle_style))
    story.append(Paragraph(_safe(diagram_title), title_style))
    story.append(
        Paragraph(
            f"<b>Category:</b> {_safe(diagram_type)} &nbsp;|&nbsp; "
            f"<b>Image Clarity:</b> {_safe(clarity)} &nbsp;|&nbsp; "
            f"<b>Generated:</b> {_safe(generated_at)}",
            body_style,
        )
    )
    story.append(Spacer(1, 8))

    # Section 1
    story.append(Paragraph("1. What Is This Diagram About?", section_style))
    story.append(Paragraph(_safe(analysis.get("what_is_this_about", "")), body_style))

    # Section 2
    story.append(Paragraph("2. How to Read and Understand This Diagram", section_style))
    story.append(Paragraph(_safe(analysis.get("how_to_read", "")), body_style))

    # Section 3
    story.append(Paragraph("3. Explanation of Each Component", section_style))
    components = analysis.get("components") or []
    if components:
        for comp in components:
            name = _safe(comp.get("name", "Component"))
            label = _safe(comp.get("visible_label", ""))
            story.append(Paragraph(f"{name} (Label: {label})", subheading_style))
            story.append(Paragraph(f"<b>What it is:</b> {_safe(comp.get('what_is_it', ''))}", bullet_style))
            story.append(Paragraph(f"<b>What it does:</b> {_safe(comp.get('what_does_it_do', ''))}", bullet_style))
            story.append(Paragraph(f"<b>Why it is used:</b> {_safe(comp.get('why_used', ''))}", bullet_style))
            story.append(Paragraph(f"<b>How it works:</b> {_safe(comp.get('how_it_works', ''))}", bullet_style))
            story.append(Paragraph(f"<b>How it connects:</b> {_safe(comp.get('how_connected', ''))}", bullet_style))
    else:
        story.append(Paragraph("No separate components were identified.", body_style))

    # Section 4
    story.append(Paragraph("4. Connections Between Components", section_style))
    connections = analysis.get("connections") or []
    if connections:
        for conn in connections:
            story.append(
                Paragraph(
                    f"&bull; <b>{_safe(conn.get('title', 'Connection'))}:</b> {_safe(conn.get('explanation', ''))}",
                    bullet_style,
                )
            )
    else:
        story.append(Paragraph("No clear connections were identified.", body_style))

    # Section 5
    story.append(Paragraph("5. How Does the Complete Diagram Work?", section_style))
    steps = analysis.get("working_steps") or []
    if steps:
        for step in steps:
            story.append(Paragraph(_safe(step.get("step_title", "Step")), subheading_style))
            story.append(Paragraph(_safe(step.get("description", "")), bullet_style))
    else:
        story.append(Paragraph("Step-by-step working could not be extracted.", body_style))

    # Section 6
    story.append(Paragraph("6. Real-World Example", section_style))
    story.append(Paragraph(_safe(analysis.get("real_world_example", "")), body_style))

    # Section 7
    story.append(Paragraph("7. Important Terms and Their Meanings", section_style))
    terms = analysis.get("technical_terms") or []
    if terms:
        for item in terms:
            story.append(
                Paragraph(
                    f"&bull; <b>{_safe(item.get('term', ''))}:</b> {_safe(item.get('simple_meaning', ''))} "
                    f"<i>(Why it matters: {_safe(item.get('why_important', ''))})</i>",
                    bullet_style,
                )
            )
    else:
        story.append(Paragraph("No extra technical terms listed.", body_style))

    # Section 8
    story.append(Paragraph("8. Important Points to Remember", section_style))
    points = analysis.get("important_points") or []
    if points:
        for pt in points:
            story.append(Paragraph(f"&bull; {_safe(pt)}", bullet_style))
    else:
        story.append(Paragraph("Review the steps and component roles above.", body_style))

    # Honest clarity notes
    uncertainties = analysis.get("uncertainties") or []
    if uncertainties:
        story.append(Paragraph("Notes on Image Clarity", section_style))
        for note in uncertainties:
            story.append(Paragraph(f"&bull; {_safe(note)}", bullet_style))

    # Section 9
    story.append(Paragraph("9. Conclusion", section_style))
    story.append(Paragraph(_safe(analysis.get("conclusion", "")), body_style))

    # Viva Questions
    viva_questions = analysis.get("viva_questions") or []
    if viva_questions:
        story.append(Paragraph("Viva Questions & Answers", section_style))
        for idx, vq in enumerate(viva_questions, start=1):
            story.append(Paragraph(f"<b>Q{idx}: {_safe(vq.get('question', ''))}</b>", body_style))
            story.append(Paragraph(f"<b>Answer:</b> {_safe(vq.get('answer', ''))}", bullet_style))
            story.append(Spacer(1, 3))

    doc.build(story)
    return pdf_path