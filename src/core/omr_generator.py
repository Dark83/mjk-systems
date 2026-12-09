# -*- coding: utf-8 -*-
"""OMR bubble-sheet PDF generator (reportlab).

Produces a printable answer sheet with:
  - Header band (university / college / department / title) + optional logo
  - Four corner fiducial squares for robust OpenCV alignment
  - A student-ID bubble grid (digits 0-9 per column)
  - Answer bubbles laid out in balanced columns (2..5 options each)
  - Optional teacher essay-score area (hybrid mode)

The geometry is written to a sidecar JSON ("template") so the scanner knows
exactly where every bubble sits, independent of printer scaling.
"""
import json
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader

try:
    import arabic_reshaper
    from bidi.algorithm import get_display
    def ar(txt):
        return get_display(arabic_reshaper.reshape(str(txt)))
except Exception:                       # pragma: no cover
    def ar(txt):
        return str(txt)

OPTION_LETTERS = ["A", "B", "C", "D", "E"]
FIDUCIAL = 7 * mm          # corner square size
BUBBLE_R = 3.1 * mm        # bubble radius


def _fiducials(c, w, h, m):
    c.setFillColorRGB(0, 0, 0)
    for x, y in [(m, h - m - FIDUCIAL), (w - m - FIDUCIAL, h - m - FIDUCIAL),
                 (m, m), (w - m - FIDUCIAL, m)]:
        c.rect(x, y, FIDUCIAL, FIDUCIAL, fill=1, stroke=0)
    return [(m, h - m - FIDUCIAL), (w - m - FIDUCIAL, h - m - FIDUCIAL),
            (m, m), (w - m - FIDUCIAL, m)]


def _bubble(c, cx, cy, label=None):
    c.setLineWidth(0.8)
    c.setStrokeColorRGB(0.25, 0.25, 0.25)
    c.circle(cx, cy, BUBBLE_R, stroke=1, fill=0)
    if label:
        c.setFont("Helvetica", 6.5)
        c.setFillColorRGB(0.3, 0.3, 0.3)
        c.drawCentredString(cx, cy - 2.3, str(label))


def generate(path, *, settings=None, title="Exam", subject="",
             num_questions=50, num_options=4, id_digits=6,
             grade_out_of=100, hybrid=False, essay_max=40,
             landscape_mode=False, logo_path=None):
    """Create the PDF at *path* and return the template dict."""
    settings = settings or {}
    pagesize = landscape(A4) if landscape_mode else A4
    w, h = pagesize
    m = 10 * mm
    c = canvas.Canvas(path, pagesize=pagesize)

    tpl = {"page": [w, h], "fiducial": FIDUCIAL, "bubble_r": BUBBLE_R,
           "num_questions": num_questions, "num_options": num_options,
           "id_digits": id_digits, "grade_out_of": grade_out_of,
           "hybrid": hybrid, "essay_max": essay_max,
           "id_bubbles": [], "answer_bubbles": {}}

    corners = _fiducials(c, w, h, m)
    tpl["corners"] = corners

    # ---- Header ----
    top = h - m - FIDUCIAL - 6 * mm
    if logo_path:
        try:
            c.drawImage(ImageReader(logo_path), m + 4 * mm, top - 20 * mm,
                        width=20 * mm, height=20 * mm, mask='auto',
                        preserveAspectRatio=True)
        except Exception:
            pass
    c.setFont("Helvetica-Bold", 13)
    c.setFillColorRGB(0, 0, 0)
    uni = settings.get("university_en", "University Name")
    col = settings.get("college_en", "College Name")
    dep = settings.get("department_en", "Department Name")
    c.drawCentredString(w / 2, top, uni)
    c.setFont("Helvetica", 10)
    c.drawCentredString(w / 2, top - 6 * mm, f"{col}  -  {dep}")
    c.setFont("Helvetica-Bold", 12)
    c.drawCentredString(w / 2, top - 13 * mm, f"{title}   {subject}")
    c.setFont("Helvetica", 9)
    c.drawCentredString(w / 2, top - 19 * mm, f"Grade out of: {grade_out_of}")

    # ---- Student info block (handwritten) in the top-left area ----
    try:
        from core import fonts as _fonts
        af = _fonts.register()
    except Exception:
        af = "Helvetica"
    info_top = top - 30 * mm + 6 * mm
    R = m + 110 * mm                     # right edge: Arabic label anchored here (left of ID grid)
    line_end = R - 22 * mm               # writing line stops just left of the label
    line_start = m + 4 * mm              # left end of the writing line
    fields_ar = [("الاسم", "Name"), ("الكلية", "College"),
                 ("القسم", "Department"), ("المادة", "Subject"),
                 ("التاريخ", "Date")]
    c.setStrokeColorRGB(0.35, 0.35, 0.35)
    c.setLineWidth(0.7)
    for i, (lab_ar, lab_en) in enumerate(fields_ar):
        y = info_top - i * 9 * mm
        c.setFillColorRGB(0, 0, 0)
        c.setFont(af, 11)
        c.drawRightString(R, y, ar(f": {lab_ar}"))
        c.line(line_start, y - 1 * mm, line_end, y - 1 * mm)

    # ---- Student ID grid ----
    id_x0 = w - m - FIDUCIAL - 6 * mm - id_digits * 9 * mm
    id_y0 = top - 30 * mm
    c.setFont("Helvetica-Bold", 9)
    c.drawString(id_x0, id_y0 + 6 * mm, "Student ID")
    for d in range(id_digits):
        cx = id_x0 + d * 9 * mm + 4 * mm
        col_cells = []
        for v in range(10):
            cy = id_y0 - v * 7 * mm
            _bubble(c, cx, cy, v)
            col_cells.append([round(cx, 2), round(cy, 2)])
        tpl["id_bubbles"].append(col_cells)

    # ---- Answer area (bounds-aware so bubbles never touch the fiducial zone) ----
    opt = min(max(num_options, 2), 5)
    letters = OPTION_LETTERS[:opt]
    row_h = 8 * mm
    safe_margin = FIDUCIAL + 8 * mm                 # keep clear of corner squares
    area_top = id_y0 - 10 * (7 * mm) - 12 * mm
    # leave room for the teacher box at the bottom-left when hybrid
    area_bottom = m + safe_margin + (20 * mm if hybrid else 0)
    rows_fit = max(1, int((area_top - area_bottom) // row_h))
    ncols = max(1, -(-num_questions // rows_fit))   # columns needed
    rows_per_col = -(-num_questions // ncols)        # balanced rows per column
    opt_gap = 8 * mm
    col_block = (opt + 1) * opt_gap                  # question number + options
    usable_w = w - 2 * m - 2 * safe_margin
    col_w = max(col_block, usable_w / ncols)
    q = 1
    for col_i in range(ncols):
        base_x = m + safe_margin + col_i * col_w + 6 * mm
        for r in range(rows_per_col):
            if q > num_questions:
                break
            cy = area_top - r * row_h
            c.setFont("Helvetica-Bold", 8)
            c.setFillColorRGB(0, 0, 0)
            c.drawRightString(base_x - 2 * mm, cy - 2.3, str(q))
            cells = []
            for oi, L in enumerate(letters):
                cx = base_x + 4 * mm + oi * opt_gap
                _bubble(c, cx, cy, L)
                cells.append([round(cx, 2), round(cy, 2)])
            tpl["answer_bubbles"][str(q)] = cells
            q += 1

    # ---- Teacher essay area (hybrid) ----
    if hybrid:
        c.setFont("Helvetica-Bold", 9)
        c.setFillColorRGB(0, 0, 0)
        bx, by = m + 4 * mm, m + FIDUCIAL + 6 * mm
        c.rect(bx, by, 70 * mm, 16 * mm, stroke=1, fill=0)
        c.drawString(bx + 2 * mm, by + 11 * mm, "TEACHER USE ONLY")
        c.drawString(bx + 2 * mm, by + 3 * mm, f"Essay Score (0 - {essay_max}):  __________")
        tpl["teacher_box"] = [round(bx, 2), round(by, 2), 70 * mm, 16 * mm]

    c.showPage()
    c.save()
    return tpl


if __name__ == "__main__":
    t = generate("/tmp/sample_omr.pdf", title="Midterm Exam", subject="- Cybersecurity",
                 num_questions=50, num_options=4, id_digits=6, hybrid=True)
    json.dump(t, open("/tmp/sample_omr.json", "w"))
    print("questions:", len(t["answer_bubbles"]), "id cols:", len(t["id_bubbles"]))
