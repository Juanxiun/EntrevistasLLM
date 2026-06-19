import io
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


class PdfExportService:

    @staticmethod
    def _bullet_list(items, style):
        if not items:
            return Paragraph("—", style)
        lines = "<br/>".join(f"• {item}" for item in items)
        return Paragraph(lines, style)

    @staticmethod
    def generate_feedback_pdf(interview):
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            rightMargin=50,
            leftMargin=50,
            topMargin=50,
            bottomMargin=50,
        )

        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            "Title",
            parent=styles["Heading1"],
            fontSize=18,
            spaceAfter=12,
        )
        heading = ParagraphStyle(
            "Heading",
            parent=styles["Heading2"],
            fontSize=13,
            spaceBefore=14,
            spaceAfter=6,
        )
        body = styles["Normal"]
        body.spaceAfter = 6

        evaluation = interview.get("evaluation") or {}
        profile = interview.get("candidate_profile") or {}
        answers = interview.get("answers") or {}
        questions = interview.get("questions") or []

        veredicto = (evaluation.get("veredicto") or "").upper()
        is_positive = veredicto in ("APTO", "POSITIVO", "APROBADO")

        story = [
            Paragraph("Reporte de Entrevista Técnica", title_style),
            Paragraph(
                f"<b>Candidato:</b> {interview.get('nombre', 'N/A')}<br/>"
                f"<b>Puesto:</b> {interview.get('titulo', 'N/A')}<br/>"
                f"<b>Fecha:</b> {interview.get('created_at', datetime.utcnow().isoformat())}",
                body,
            ),
            Spacer(1, 0.2 * inch),
        ]

        verdict_color = colors.green if is_positive else colors.red
        verdict_style = ParagraphStyle(
            "Verdict",
            parent=styles["Heading2"],
            fontSize=14,
            textColor=verdict_color,
            spaceAfter=10,
        )
        story.append(Paragraph(f"Veredicto: {veredicto or 'N/A'}", verdict_style))

        scores = [
            ["Métrica", "Puntaje"],
            ["General", str(evaluation.get("score_general", "—"))],
            ["Backend", str(evaluation.get("score_backend", "—"))],
            ["Frontend", str(evaluation.get("score_frontend", "—"))],
            ["Bases de datos", str(evaluation.get("score_bases_datos", "—"))],
            ["API REST", str(evaluation.get("score_api_rest", "—"))],
            ["Python", str(evaluation.get("score_python", "—"))],
            ["% Dominio", str(evaluation.get("porcentaje_domino", "—"))],
        ]
        table = Table(scores, colWidths=[3 * inch, 2 * inch])
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e3a5f")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
        ]))
        story.append(table)
        story.append(Spacer(1, 0.2 * inch))

        for label, key in [
            ("Fortalezas", "fortalezas"),
            ("Debilidades", "debilidades"),
            ("Áreas de dominio", "areas_dominio"),
            ("Áreas a mejorar", "areas_mejorar"),
            ("Recomendaciones", "recomendaciones"),
        ]:
            story.append(Paragraph(label, heading))
            story.append(PdfExportService._bullet_list(evaluation.get(key, []), body))

        story.append(Paragraph("Respuestas del candidato", heading))
        q_map = {str(q.get("id")): q.get("question", "") for q in questions}
        if isinstance(answers, dict):
            for qid, answer in answers.items():
                question_text = q_map.get(str(qid), f"Pregunta {qid}")
                story.append(Paragraph(f"<b>{question_text}</b>", body))
                clean = str(answer).replace("<", "&lt;").replace(">", "&gt;")
                story.append(Paragraph(clean or "—", body))
                story.append(Spacer(1, 0.1 * inch))

        if profile.get("resumen"):
            story.append(Paragraph("Resumen del perfil", heading))
            story.append(Paragraph(profile.get("resumen", ""), body))

        doc.build(story)
        buffer.seek(0)
        return buffer
