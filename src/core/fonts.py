# -*- coding: utf-8 -*-
"""Register a bundled Arabic-capable TTF font with reportlab (once)."""
import os, sys

_REGISTERED = None
AR_FONT = "NotoNaskhArabic"
AR_FONT_BOLD = "NotoNaskhArabic-Bold"


def _assets_dir():
    # works both from source and from a PyInstaller bundle
    base = getattr(sys, "_MEIPASS", None)
    if base:
        p = os.path.join(base, "assets", "fonts")
        if os.path.isdir(p):
            return p
    return os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        "assets", "fonts")


def register():
    """Register the Arabic font with reportlab. Returns the regular font name."""
    global _REGISTERED
    if _REGISTERED:
        return _REGISTERED
    try:
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont
        d = _assets_dir()
        reg = os.path.join(d, "NotoNaskhArabic-Regular.ttf")
        bold = os.path.join(d, "NotoNaskhArabic-Bold.ttf")
        if os.path.exists(reg):
            pdfmetrics.registerFont(TTFont(AR_FONT, reg))
            if os.path.exists(bold):
                pdfmetrics.registerFont(TTFont(AR_FONT_BOLD, bold))
            else:
                pdfmetrics.registerFont(TTFont(AR_FONT_BOLD, reg))
            _REGISTERED = AR_FONT
            return AR_FONT
    except Exception:
        pass
    _REGISTERED = "Helvetica"
    return _REGISTERED
