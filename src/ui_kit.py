# -*- coding: utf-8 -*-
"""Reusable styled widgets for MJK Systems v2."""
from PyQt5.QtWidgets import (QFrame, QLabel, QVBoxLayout, QHBoxLayout, QPushButton,
                             QLineEdit, QComboBox, QSpinBox, QWidget, QGraphicsDropShadowEffect)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QColor
import theme


def _shadow(w, blur=28, dy=6, alpha=22):
    e = QGraphicsDropShadowEffect(w)
    e.setBlurRadius(blur); e.setXOffset(0); e.setYOffset(dy)
    e.setColor(QColor(15, 23, 42, alpha))
    w.setGraphicsEffect(e)


class Card(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("Card")
        _shadow(self)
        self.v = QVBoxLayout(self)
        self.v.setContentsMargins(20, 18, 20, 18)
        self.v.setSpacing(12)

    def add(self, w):
        self.v.addWidget(w); return w


def title(text, obj="CardTitle"):
    l = QLabel(text); l.setObjectName(obj); return l


def stat(value, label, color=None):
    c = Card()
    v = QLabel(str(value)); v.setObjectName("StatValue")
    if color: v.setStyleSheet(f"color:{color}; font-size:30px; font-weight:800;")
    lb = QLabel(label); lb.setObjectName("StatLabel")
    c.add(v); c.add(lb)
    return c


def field(label, widget):
    wrap = QWidget(); lay = QVBoxLayout(wrap)
    lay.setContentsMargins(0, 0, 0, 0); lay.setSpacing(4)
    l = QLabel(label); l.setObjectName("FieldLabel")
    lay.addWidget(l); lay.addWidget(widget)
    return wrap


def line(placeholder="", text=""):
    e = QLineEdit(); e.setPlaceholderText(placeholder)
    if text: e.setText(text)
    return e


def combo(items):
    c = QComboBox(); c.addItems(items); return c


def spin(lo, hi, val):
    s = QSpinBox(); s.setRange(lo, hi); s.setValue(val); return s


def primary_btn(text):
    b = QPushButton(text); b.setObjectName("Primary"); b.setCursor(Qt.PointingHandCursor); return b


def ghost_btn(text):
    b = QPushButton(text); b.setObjectName("Ghost"); b.setCursor(Qt.PointingHandCursor); return b
