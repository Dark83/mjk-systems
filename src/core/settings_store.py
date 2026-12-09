# -*- coding: utf-8 -*-
"""Load / save ah_settings.json next to the app (and in the user's app folder)."""
import os, json

DEFAULTS = {
    "university_en": "University Name", "college_en": "College Name",
    "department_en": "Department Name", "semester_en": "1st Semester",
    "university_ar": "اسم الجامعة", "college_ar": "اسم الكلية",
    "department_ar": "اسم القسم", "semester_ar": "الفصل الدراسي الأول",
    "year": "2025-2026", "logo": "",
}


def _path():
    base = os.path.join(os.path.expanduser("~"), "MJK Systems Files")
    try:
        os.makedirs(base, exist_ok=True)
    except Exception:
        base = os.path.abspath(".")
    return os.path.join(base, "ah_settings.json")


def load():
    p = _path()
    data = dict(DEFAULTS)
    try:
        if os.path.exists(p):
            with open(p, "r", encoding="utf-8") as f:
                data.update(json.load(f))
    except Exception:
        pass
    return data


def save(data):
    p = _path()
    merged = dict(DEFAULTS); merged.update(data or {})
    with open(p, "w", encoding="utf-8") as f:
        json.dump(merged, f, ensure_ascii=False, indent=4)
    return p
