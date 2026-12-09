# -*- coding: utf-8 -*-
"""Visual theme for MJK Systems v2 — modern, clean, RTL-friendly."""

# ---- Color palette (light) ----
PRIMARY       = "#2563EB"   # blue-600
PRIMARY_DARK  = "#1D4ED8"   # blue-700
PRIMARY_LT    = "#EFF4FF"   # very light blue tint
ACCENT        = "#0EA5A4"   # teal accent
BG            = "#F5F7FB"   # app background
CARD          = "#FFFFFF"
SIDEBAR       = "#0F172A"   # slate-900 (dark sidebar)
SIDEBAR_ITEM  = "#CBD5E1"   # slate-300 (idle text)
SIDEBAR_HOVER = "#1E293B"
SIDEBAR_ACTIVE= "#2563EB"
TEXT          = "#0F172A"   # near-black
TEXT_MUTED    = "#64748B"   # slate-500
BORDER        = "#E2E8F0"   # slate-200
SUCCESS       = "#16A34A"
WARNING       = "#F59E0B"
DANGER        = "#DC2626"

FONT_FAMILY = '"Noto Sans Arabic", "Noto Sans Arabic UI", "Segoe UI", Arial'

def stylesheet():
    return f"""
    * {{ font-family: {FONT_FAMILY}; }}
    QMainWindow, QWidget#Root {{ background: {BG}; }}

    /* ---- Sidebar ---- */
    QFrame#Sidebar {{ background: {SIDEBAR}; }}
    QLabel#Brand {{ color: #FFFFFF; font-size: 20px; font-weight: 800; padding: 6px 4px; }}
    QLabel#BrandSub {{ color: {SIDEBAR_ITEM}; font-size: 11px; padding: 0 4px 10px 4px; }}
    QPushButton#NavItem {{
        color: {SIDEBAR_ITEM}; background: transparent; border: none;
        text-align: right; padding: 12px 16px; border-radius: 10px;
        font-size: 14px; font-weight: 600;
    }}
    QPushButton#NavItem:hover {{ background: {SIDEBAR_HOVER}; color: #FFFFFF; }}
    QPushButton#NavItem:checked {{ background: {SIDEBAR_ACTIVE}; color: #FFFFFF; }}
    QLabel#NavFooter {{ color: #475569; font-size: 10px; padding: 8px 4px; }}

    /* ---- Header ---- */
    QFrame#Header {{ background: {CARD}; border-bottom: 1px solid {BORDER}; }}
    QLabel#PageTitle {{ color: {TEXT}; font-size: 22px; font-weight: 800; }}
    QLabel#PageSub   {{ color: {TEXT_MUTED}; font-size: 13px; }}

    /* ---- Cards ---- */
    QFrame#Card {{ background: {CARD}; border: 1px solid {BORDER}; border-radius: 16px; }}
    QLabel#CardTitle {{ color: {TEXT}; font-size: 15px; font-weight: 700; }}
    QLabel#CardHint  {{ color: {TEXT_MUTED}; font-size: 12px; }}
    QLabel#StatValue {{ color: {PRIMARY}; font-size: 30px; font-weight: 800; }}
    QLabel#StatLabel {{ color: {TEXT_MUTED}; font-size: 12px; font-weight: 600; }}

    /* ---- Inputs ---- */
    QLineEdit, QComboBox, QSpinBox, QTextEdit {{
        background: {CARD}; border: 1px solid {BORDER}; border-radius: 10px;
        padding: 9px 12px; font-size: 13px; color: {TEXT}; selection-background-color: {PRIMARY};
    }}
    QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QTextEdit:focus {{ border: 1px solid {PRIMARY}; }}
    QComboBox::drop-down {{ border: none; width: 24px; }}
    QLabel#FieldLabel {{ color: {TEXT}; font-size: 12px; font-weight: 600; padding-bottom: 2px; }}

    /* ---- Buttons ---- */
    QPushButton#Primary {{
        background: {PRIMARY}; color: #FFFFFF; border: none; border-radius: 10px;
        padding: 11px 20px; font-size: 13px; font-weight: 700;
    }}
    QPushButton#Primary:hover {{ background: {PRIMARY_DARK}; }}
    QPushButton#Ghost {{
        background: {PRIMARY_LT}; color: {PRIMARY_DARK}; border: 1px solid {BORDER};
        border-radius: 10px; padding: 11px 20px; font-size: 13px; font-weight: 700;
    }}
    QPushButton#Ghost:hover {{ background: #E3ECFF; }}

    /* ---- Tables ---- */
    QTableWidget {{ background: {CARD}; border: 1px solid {BORDER}; border-radius: 12px; gridline-color: {BORDER}; }}
    QHeaderView::section {{ background: {PRIMARY_LT}; color: {PRIMARY_DARK}; padding: 8px; border: none; font-weight: 700; }}
    QTableWidget::item {{ padding: 6px; }}

    QProgressBar {{ background: {BORDER}; border: none; border-radius: 8px; height: 14px; text-align: center; }}
    QProgressBar::chunk {{ background: {PRIMARY}; border-radius: 8px; }}

    QScrollArea {{ border: none; background: transparent; }}
    QScrollBar:vertical {{ background: transparent; width: 10px; margin: 2px; }}
    QScrollBar::handle:vertical {{ background: #CBD5E1; border-radius: 5px; min-height: 30px; }}
    QScrollBar::add-line, QScrollBar::sub-line {{ height: 0; }}
    """
