# -*- coding: utf-8 -*-
"""Settings page — load/edit/save ah_settings.json, upload logo."""
import os
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QFileDialog, QMessageBox, QScrollArea)
from PyQt5.QtCore import Qt
import theme, ui_kit as kit
from core import settings_store


class SettingsPage(QScrollArea):
    def __init__(self, on_saved=None):
        super().__init__()
        self.setWidgetResizable(True)
        self.on_saved = on_saved
        self.data = settings_store.load()
        w = QWidget(); v = QVBoxLayout(w); v.setContentsMargins(28, 24, 28, 24); v.setSpacing(18)
        self.fields = {}

        g = QHBoxLayout(); g.setSpacing(18)
        ar = kit.Card(); ar.add(kit.title("البيانات بالعربية (للنماذج والملصقات)"))
        for key, lbl in [("university_ar", "اسم الجامعة"), ("college_ar", "اسم الكلية"),
                         ("department_ar", "اسم القسم"), ("semester_ar", "الفصل الدراسي")]:
            e = kit.line(text=self.data.get(key, "")); self.fields[key] = e
            ar.add(kit.field(lbl, e))
        en = kit.Card(); en.add(kit.title("English Details (OMR Sheet)"))
        for key, lbl in [("university_en", "University"), ("college_en", "College"),
                         ("department_en", "Department"), ("year", "Academic Year")]:
            e = kit.line(text=self.data.get(key, "")); self.fields[key] = e
            en.add(kit.field(lbl, e))
        g.addWidget(ar, 1); g.addWidget(en, 1)
        v.addLayout(g)

        logo = kit.Card(); logo.add(kit.title("الشعار الرسمي"))
        lr = QHBoxLayout()
        btn = kit.ghost_btn("رفع الشعار"); btn.clicked.connect(self.upload_logo)
        self.logo_status = QLabel(self._logo_text())
        self.logo_status.setStyleSheet(f"color:{theme.TEXT_MUTED};")
        lr.addWidget(btn); lr.addWidget(self.logo_status); lr.addStretch(1)
        logo.v.addLayout(lr)
        v.addWidget(logo)

        save_row = QHBoxLayout(); save_row.addStretch(1)
        sbtn = kit.primary_btn("حفظ الإعدادات"); sbtn.clicked.connect(self.save)
        save_row.addWidget(sbtn); v.addLayout(save_row)
        v.addStretch(1)
        self.setWidget(w)

    def _logo_text(self):
        p = self.data.get("logo", "")
        return os.path.basename(p) if p else "لم يتم اختيار شعار"

    def upload_logo(self):
        path, _ = QFileDialog.getOpenFileName(self, "اختر الشعار", "",
                                              "الصور (*.png *.jpg *.jpeg)")
        if path:
            self.data["logo"] = path
            self.logo_status.setText(os.path.basename(path))

    def save(self):
        for key, e in self.fields.items():
            self.data[key] = e.text()
        try:
            p = settings_store.save(self.data)
            if self.on_saved:
                self.on_saved(dict(self.data))
            QMessageBox.information(self, "تم", f"تم حفظ الإعدادات بنجاح.\n{p}")
        except Exception as ex:
            QMessageBox.critical(self, "خطأ", f"تعذّر حفظ الإعدادات:\n{ex}")

    def current(self):
        for key, e in self.fields.items():
            self.data[key] = e.text()
        return dict(self.data)
