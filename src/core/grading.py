# -*- coding: utf-8 -*-
"""OMR grading engine (OpenCV).

Given a scanned page image and the template produced by omr_generator.generate(),
this module:
  1. finds the four corner fiducial squares,
  2. computes a homography from template (PDF) coords to image pixels,
  3. samples every bubble and decides filled / empty,
  4. reads the student ID and the chosen answers,
  5. (optionally) scores against an answer key.

Coordinates in the template are in PDF points with the origin at the bottom-left;
the homography absorbs the Y-flip, so no manual flipping is needed.
"""
import numpy as np
import cv2


# ---------- fiducial detection ----------
def _find_fiducials(gray):
    """Return 4 fiducial centers (px) ordered TL, TR, BL, BR, or None."""
    h, w = gray.shape
    _, th = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV | cv2.THRESH_OTSU)
    cnts, _ = cv2.findContours(th, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cands = []
    page_area = w * h
    for c in cnts:
        a = cv2.contourArea(c)
        if a < page_area * 0.00015 or a > page_area * 0.02:
            continue
        x, y, bw, bh = cv2.boundingRect(c)
        ar = bw / float(bh) if bh else 0
        if 0.6 < ar < 1.6:
            fill = a / float(bw * bh)
            if fill > 0.7:                       # solid square
                cands.append((x + bw / 2.0, y + bh / 2.0, a))
    if len(cands) < 4:
        return None
    # pick the 4 extreme corners
    pts = np.array([(cx, cy) for cx, cy, _ in cands])
    s = pts.sum(1); d = np.diff(pts, axis=1).ravel()
    tl = pts[np.argmin(s)]; br = pts[np.argmax(s)]
    tr = pts[np.argmin(d)]; bl = pts[np.argmax(d)]
    return np.array([tl, tr, bl, br], dtype=np.float32)


def _template_corner_centers(tpl):
    fid = tpl["fiducial"]
    cs = tpl["corners"]            # order TL, TR, BL, BR (bottom-left of each square)
    return np.array([[x + fid / 2.0, y + fid / 2.0] for x, y in cs], dtype=np.float32)


def _homography(tpl, gray):
    img_fid = _find_fiducials(gray)
    if img_fid is None:
        return None
    tpl_fid = _template_corner_centers(tpl)
    H, _ = cv2.findHomography(tpl_fid, img_fid, cv2.RANSAC)
    return H


def _project(H, pts):
    pts = np.array(pts, dtype=np.float32).reshape(-1, 1, 2)
    out = cv2.perspectiveTransform(pts, H).reshape(-1, 2)
    return out


def _darkness(gray, cx, cy, r):
    """Mean darkness (0..1, 1=black) inside a disk of radius r at (cx,cy)."""
    h, w = gray.shape
    x0, x1 = max(0, int(cx - r)), min(w, int(cx + r) + 1)
    y0, y1 = max(0, int(cy - r)), min(h, int(cy + r) + 1)
    if x1 <= x0 or y1 <= y0:
        return 0.0
    patch = gray[y0:y1, x0:x1].astype(np.float32)
    yy, xx = np.ogrid[y0:y1, x0:x1]
    mask = (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r
    vals = patch[mask]
    if vals.size == 0:
        return 0.0
    return float(1.0 - vals.mean() / 255.0)


class GradeResult:
    def __init__(self):
        self.student_id = ""
        self.answers = {}        # q(str) -> letter or "" (blank) / "?" (multiple)
        self.score = None
        self.raw_correct = 0
        self.total = 0
        self.flags = []

    def as_dict(self):
        return {"student_id": self.student_id, "answers": self.answers,
                "score": self.score, "raw_correct": self.raw_correct,
                "total": self.total, "flags": self.flags}


def grade_image(img, tpl, answer_key=None, fill_thresh=0.35, margin=0.12):
    """img: BGR or gray ndarray. answer_key: {q(str): letter}. Returns GradeResult."""
    if img.ndim == 3:
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    else:
        gray = img
    res = GradeResult()
    H = _homography(tpl, gray)
    if H is None:
        res.flags.append("alignment_failed")
        return res

    # scale bubble radius into image space (approx via corner distance ratio)
    tpl_fid = _template_corner_centers(tpl)
    img_fid = _project(H, tpl_fid)
    tpl_wide = np.linalg.norm(tpl_fid[1] - tpl_fid[0])
    img_wide = np.linalg.norm(img_fid[1] - img_fid[0])
    scale = (img_wide / tpl_wide) if tpl_wide else 1.0
    r = max(4, tpl["bubble_r"] * scale * 0.62)

    letters = ["A", "B", "C", "D", "E"][:tpl["num_options"]]

    # ---- student ID ----
    sid = ""
    for col in tpl["id_bubbles"]:
        ipts = _project(H, col)
        darks = [_darkness(gray, x, y, r) for x, y in ipts]
        v = int(np.argmax(darks))
        sid += str(v) if darks[v] >= fill_thresh else ""
    res.student_id = sid

    # ---- answers ----
    correct = 0; total = 0
    for q, cells in tpl["answer_bubbles"].items():
        ipts = _project(H, cells)
        darks = np.array([_darkness(gray, x, y, r) for x, y in ipts])
        order = np.argsort(darks)[::-1]
        best, second = darks[order[0]], (darks[order[1]] if len(order) > 1 else 0)
        if best < fill_thresh:
            res.answers[q] = ""                       # blank
        elif second >= fill_thresh and (best - second) < margin:
            res.answers[q] = "?"                       # multiple marks
        else:
            res.answers[q] = letters[order[0]]
        if answer_key and q in answer_key:
            total += 1
            if res.answers[q] == answer_key[q]:
                correct += 1
    res.raw_correct = correct
    res.total = total
    if answer_key and total:
        res.score = round(correct / total * tpl.get("grade_out_of", 100), 2)
    return res


def grade_pdf_page(pdf_path, page_index, tpl, answer_key=None, dpi=200):
    import pymupdf
    doc = pymupdf.open(pdf_path)
    page = doc[page_index]
    pix = page.get_pixmap(dpi=dpi)
    buf = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
    if pix.n == 4:
        buf = cv2.cvtColor(buf, cv2.COLOR_RGBA2BGR)
    elif pix.n == 3:
        buf = cv2.cvtColor(buf, cv2.COLOR_RGB2BGR)
    return grade_image(buf, tpl, answer_key)
