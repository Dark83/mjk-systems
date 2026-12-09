# -*- coding: utf-8 -*-
"""OMR generator page — configure, generate PDF, preview."""
import os, json
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFileDialog,
                             QMessageBox, QScrollArea)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPixmap
import theme, ui_kit as kit


class GeneratorPage(QScrollArea):
    def __init__(self, settings_provider=None):
        super().__init__()
        self.setWidgetResizable(True)
        self.settings_provider = settings_provider
        self.logo_override = None
        w = QWidget(); v = QVBoxLayout(w); v.setContentsMargins(28, 24, 28, 24); v.setSpacing(18)
        g = QHBoxLayout(); g.setSpacing(18)

        left = kit.Card(); left.add(kit.title("إعدادات النموذج"))
        self.title_in = kit.line("مثال: امتحان منتصف الفصل"); left.add(kit.field("عنوان الاختبار", self.title_in))
        self.subject_in = kit.line("مثال: أمن سيبراني"); left.add(kit.field("المادة", self.subject_in))
        r1 = QHBoxLayout()
        self.nq = kit.spin(1, 200, 50); r1.addWidget(kit.field("عدد الأسئلة", self.nq))
        self.opts = kit.combo(["2 (صح/خطأ)", "3 (A,B,C)", "4 (A,B,C,D)", "5 (A,B,C,D,E)"]); self.opts.setCurrentIndex(2)
        r1.addWidget(kit.field("عدد الخيارات", self.opts))
        left.v.addLayout(r1)
        r2 = QHBoxLayout()
        self.iddig = kit.spin(1, 12, 6); r2.addWidget(kit.field("خانات رقم الطالب", self.iddig))
        self.grade = kit.spin(1, 100, 100); r2.addWidget(kit.field("الدرجة من", self.grade))
        left.v.addLayout(r2)
        r3 = QHBoxLayout()
        self.orient = kit.combo(["عمودي", "أفقي"]); r3.addWidget(kit.field("اتجاه الصفحة", self.orient))
        self.hybrid = kit.combo(["معطّل", "مفعّل"]); r3.addWidget(kit.field("الوضع الهجين (مقالي)", self.hybrid))
        left.v.addLayout(r3)
        btns = QHBoxLayout()
        gen = kit.primary_btn("إنشاء النموذج PDF"); gen.clicked.connect(self.generate)
        lg = kit.ghost_btn("رفع شعار"); lg.clicked.connect(self.upload_logo)
        btns.addWidget(gen); btns.addWidget(lg); btns.addStretch(1)
        left.v.addLayout(btns)

        right = kit.Card(); right.add(kit.title("معاينة"))
        self.preview = QLabel("ستظهر معاينة ورقة الفقاعات هنا بعد الإنشاء")
        self.preview.setAlignment(Qt.AlignCenter); self.preview.setMinimumHeight(420)
        self.preview.setStyleSheet(f"background:{theme.PRIMARY_LT}; border:2px dashed {theme.BORDER};"
                                   f"border-radius:12px; color:{theme.TEXT_MUTED};")
        right.v.addWidget(self.preview)

        g.addWidget(left, 1); g.addWidget(right, 1)
        v.addLayout(g); v.addStretch(1)
        self.setWidget(w)

    def upload_logo(self):
        p, _ = QFileDialog.getOpenFileName(self, "اختر الشعار", "", "الصور (*.png *.jpg *.jpeg)")
        if p:
            self.logo_override = p
            QMessageBox.information(self, "تم", f"سيُستخدم الشعار: {os.path.basename(p)}")

    def generate(self):
        from core import omr_generator as G
        path, _ = QFileDialog.getSaveFileName(self, "حفظ نموذج OMR", "OMR_Template.pdf", "PDF (*.pdf)")
        if not path:
            return
        if not path.lower().endswith(".pdf"):
            path += ".pdf"
        settings = self.settings_provider() if self.settings_provider else {}
        logo = self.logo_override or settings.get("logo") or None
        try:
            tpl = G.generate(
                path, settings=settings,
                title=self.title_in.text() or "Exam", subject=self.subject_in.text(),
                num_questions=self.nq.value(), num_options=self.opts.currentIndex() + 2,
                id_digits=self.iddig.value(), grade_out_of=self.grade.value(),
                hybrid=(self.hybrid.currentIndex() == 1),
                landscape_mode=(self.orient.currentIndex() == 1), logo_path=logo)
            # sidecar template so the grader knows the geometry
            json.dump(tpl, open(os.path.splitext(path)[0] + ".omrtpl.json", "w"))
            self._show_preview(path)
            QMessageBox.information(self, "تم", f"تم إنشاء النموذج بنجاح:\n{path}")
        except Exception as ex:
            QMessageBox.critical(self, "خطأ", f"تعذّر إنشاء النموذج:\n{ex}")

    def _show_preview(self, pdf_path):
        try:
            import pymupdf
            d = pymupdf.open(pdf_path)
            pix = d[0].get_pixmap(dpi=110)
            img_path = os.path.join(os.path.dirname(pdf_path), "_preview.png")
            pix.save(img_path)
            pm = QPixmap(img_path).scaledToHeight(560, Qt.SmoothTransformation)
            self.preview.setPixmap(pm)
        except Exception:
            self.preview.setText("تعذّرت المعاينة (تم إنشاء الملف بنجاح)")
