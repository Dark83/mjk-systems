# -*- coding: utf-8 -*-
"""Report generation — student scores PDF and detailed-answers Excel."""
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.platypus import (SimpleDocTemplate, Table, TableStyle, Paragraph,
                                Spacer, Image)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER

try:
    import arabic_reshaper
    from bidi.algorithm import get_display
    def ar(t):
        return get_display(arabic_reshaper.reshape(str(t)))
except Exception:                       # pragma: no cover
    def ar(t):
        return str(t)


def _header(settings):
    from core import fonts
    af = fonts.register()
    styles = getSampleStyleSheet()
    c = ParagraphStyle("c", parent=styles["Title"], alignment=TA_CENTER, fontSize=15, fontName=af)
    s = ParagraphStyle("s", parent=styles["Normal"], alignment=TA_CENTER, fontSize=10, fontName=af)
    out = []
    uni = settings.get("university_ar") or settings.get("university_en", "")
    col = settings.get("college_ar") or settings.get("college_en", "")
    dep = settings.get("department_ar") or settings.get("department_en", "")
    out.append(Paragraph(ar(uni), c))
    out.append(Paragraph(ar(f"{col} - {dep}"), s))
    out.append(Spacer(1, 6 * mm))
    return out


def student_scores_pdf(path, rows, settings=None, title="كشف الدرجات"):
    """rows: list of dicts with id, name, score, correct, total."""
    settings = settings or {}
    from core import fonts
    af = fonts.register()
    doc = SimpleDocTemplate(path, pagesize=A4, topMargin=18 * mm, bottomMargin=16 * mm)
    story = _header(settings)
    styles = getSampleStyleSheet()
    t = ParagraphStyle("t", parent=styles["Title"], alignment=TA_CENTER, fontSize=13, fontName=af)
    story.append(Paragraph(ar(title), t))
    story.append(Spacer(1, 4 * mm))

    head = [ar("ملاحظات"), ar("الكل"), ar("صحيحة"), ar("الدرجة"), ar("الاسم"), ar("رقم الطالب")]
    data = [head]
    for d in rows:
        data.append([ar(d.get("flags", "")), str(d.get("total", "")), str(d.get("correct", "")),
                     str(d.get("score", "")), ar(d.get("name", "")), str(d.get("id", ""))])
    tbl = Table(data, repeatRows=1, hAlign="CENTER")
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2563EB")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, -1), af),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F1F5F9")]),
        ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(tbl)
    doc.build(story)
    return path


def detailed_answers_xlsx(path, rows, num_questions):
    """rows: list of dicts with id, name, answers(dict q->letter)."""
    import openpyxl
    wb = openpyxl.Workbook(); ws = wb.active; ws.title = "Answers"
    header = ["Student ID", "Name"] + [f"Q{i}" for i in range(1, num_questions + 1)]
    ws.append(header)
    for d in rows:
        ans = d.get("answers", {})
        ws.append([d.get("id", ""), d.get("name", "")] +
                  [ans.get(str(i), "") for i in range(1, num_questions + 1)])
    wb.save(path)
    return path
