# -*- coding: utf-8 -*-
"""Grading page — load template/students/key/scans, run OMR grading, export."""
import os, json
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFileDialog,
                             QMessageBox, QScrollArea, QTableWidget, QTableWidgetItem,
                             QHeaderView, QProgressBar)
from PyQt5.QtCore import Qt, QThread, pyqtSignal
import theme, ui_kit as kit


class GradeWorker(QThread):
    progress = pyqtSignal(int, int)
    done = pyqtSignal(list)
    failed = pyqtSignal(str)

    def __init__(self, tpl, key, scans_pdf, students):
        super().__init__()
        self.tpl = tpl; self.key = key; self.scans = scans_pdf; self.students = students

    def run(self):
        try:
            import pymupdf, numpy as np, cv2
            from core import grading as GR
            doc = pymupdf.open(self.scans)
            n = doc.page_count; rows = []
            for i in range(n):
                pix = doc[i].get_pixmap(dpi=200)
                buf = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
                if pix.n == 4:
                    buf = cv2.cvtColor(buf, cv2.COLOR_RGBA2BGR)
                elif pix.n == 3:
                    buf = cv2.cvtColor(buf, cv2.COLOR_RGB2BGR)
                res = GR.grade_image(buf, self.tpl, answer_key=self.key)
                name = self.students.get(res.student_id, "طالب غير معروف")
                rows.append({"id": res.student_id or "?", "name": name,
                             "score": res.score if res.score is not None else "-",
                             "correct": res.raw_correct, "total": res.total,
                             "flags": ", ".join(res.flags)})
                self.progress.emit(i + 1, n)
            self.done.emit(rows)
        except Exception as ex:
            self.failed.emit(str(ex))


class GradingPage(QScrollArea):
    def __init__(self):
        super().__init__()
        self.setWidgetResizable(True)
        self.tpl = None; self.key = None; self.students = {}; self.scans = None; self.rows = []
        w = QWidget(); v = QVBoxLayout(w); v.setContentsMargins(28, 24, 28, 24); v.setSpacing(18)

        steps = kit.Card(); steps.add(kit.title("ملفات التصحيح"))
        self.lbl_tpl = self._row(steps, "١. اختيار قالب OMR (ملف JSON بجانب الـ PDF)", "اختيار القالب", self.load_tpl)
        self.lbl_stu = self._row(steps, "٢. رفع ملف الطلاب Excel (العمود A: المعرّف، B: الاسم)", "رفع Excel", self.load_students)
        self.lbl_key = self._row(steps, "٣. رفع مفتاح الإجابة (ورقة ممسوحة مظللة بالإجابات الصحيحة)", "رفع المفتاح", self.load_key)
        self.lbl_scn = self._row(steps, "٤. رفع أوراق الطلاب الممسوحة (PDF)", "رفع الأوراق", self.load_scans)
        v.addWidget(steps)

        run = kit.Card(); run.add(kit.title("التصحيح"))
        self.pb = QProgressBar(); self.pb.setValue(0); run.v.addWidget(self.pb)
        self.status = QLabel("جاهز."); self.status.setStyleSheet(f"color:{theme.TEXT_MUTED};"); run.v.addWidget(self.status)
        rb = QHBoxLayout()
        start = kit.primary_btn("بدء التصحيح"); start.clicked.connect(self.start)
        exp = kit.ghost_btn("تصدير النتائج Excel"); exp.clicked.connect(self.export)
        rb.addWidget(start); rb.addWidget(exp); rb.addStretch(1)
        run.v.addLayout(rb)
        v.addWidget(run)

        res = kit.Card(); res.add(kit.title("النتائج"))
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["رقم الطالب", "الاسم", "الدرجة", "صحيحة/الكل", "ملاحظات"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setMinimumHeight(300)
        res.v.addWidget(self.table)
        v.addWidget(res)
        v.addStretch(1)
        self.setWidget(w)

    def _row(self, card, text, btn_text, handler):
        row = QHBoxLayout()
        b = kit.ghost_btn(btn_text); b.clicked.connect(handler); b.setFixedWidth(130)
        lab = QLabel(text); lab.setStyleSheet(f"font-size:13px; color:{theme.TEXT};"); lab.setWordWrap(True)
        status = QLabel("—"); status.setStyleSheet(f"color:{theme.TEXT_MUTED}; font-weight:700;"); status.setFixedWidth(60)
        row.addWidget(b); row.addWidget(lab, 1); row.addWidget(status)
        card.v.addLayout(row)
        return status

    def load_tpl(self):
        p, _ = QFileDialog.getOpenFileName(self, "اختر قالب OMR", "", "قالب OMR (*.omrtpl.json *.json)")
        if p:
            try:
                self.tpl = json.load(open(p))
                self.lbl_tpl.setText("✓")
            except Exception as ex:
                QMessageBox.critical(self, "خطأ", f"تعذّرت قراءة القالب:\n{ex}")

    def load_students(self):
        p, _ = QFileDialog.getOpenFileName(self, "رفع ملف الطلاب", "", "Excel (*.xlsx *.xls)")
        if not p:
            return
        try:
            import openpyxl
            wb = openpyxl.load_workbook(p); ws = wb.active
            self.students = {}
            for r in ws.iter_rows(min_row=1, values_only=True):
                if not r or r[0] is None:
                    continue
                sid = str(r[0]).strip()
                if sid.lower() in ("id", "student_id", "المعرّف", "رقم الطالب"):
                    continue
                name = str(r[1]).strip() if len(r) > 1 and r[1] else ""
                self.students[sid] = name
            self.lbl_stu.setText(f"✓ {len(self.students)}")
        except Exception as ex:
            QMessageBox.critical(self, "خطأ", f"تعذّرت قراءة ملف الطلاب:\n{ex}")

    def load_key(self):
        if not self.tpl:
            QMessageBox.warning(self, "تنبيه", "اختر قالب OMR أولاً.")
            return
        p, _ = QFileDialog.getOpenFileName(self, "رفع مفتاح الإجابة", "", "PDF (*.pdf);;الصور (*.png *.jpg *.jpeg)")
        if not p:
            return
        try:
            import numpy as np, cv2
            from core import grading as GR
            if p.lower().endswith(".pdf"):
                import pymupdf
                pix = pymupdf.open(p)[0].get_pixmap(dpi=200)
                buf = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
                buf = cv2.cvtColor(buf, cv2.COLOR_RGBA2BGR if pix.n == 4 else cv2.COLOR_RGB2BGR)
            else:
                buf = cv2.imread(p)
            res = GR.grade_image(buf, self.tpl)
            self.key = {q: a for q, a in res.answers.items() if a and a != "?"}
            self.lbl_key.setText(f"✓ {len(self.key)}")
        except Exception as ex:
            QMessageBox.critical(self, "خطأ", f"تعذّرت قراءة المفتاح:\n{ex}")

    def load_scans(self):
        p, _ = QFileDialog.getOpenFileName(self, "رفع أوراق الطلاب", "", "PDF (*.pdf)")
        if p:
            self.scans = p
            self.lbl_scn.setText("✓")

    def start(self):
        if not (self.tpl and self.key and self.scans):
            QMessageBox.warning(self, "تنبيه", "يلزم: القالب + مفتاح الإجابة + أوراق الطلاب.")
            return
        self.status.setText("جارٍ التصحيح…"); self.pb.setValue(0)
        self.worker = GradeWorker(self.tpl, self.key, self.scans, self.students)
        self.worker.progress.connect(lambda i, n: (self.pb.setMaximum(n), self.pb.setValue(i),
                                                   self.status.setText(f"جارٍ تصحيح الصفحة {i} من {n}…")))
        self.worker.done.connect(self._finished)
        self.worker.failed.connect(lambda m: QMessageBox.critical(self, "خطأ", m))
        self.worker.start()

    def _finished(self, rows):
        self.rows = rows
        self.table.setRowCount(len(rows))
        for r, d in enumerate(rows):
            for c, key in enumerate(["id", "name", "score", None, "flags"]):
                if c == 3:
                    val = f"{d['correct']}/{d['total']}"
                else:
                    val = str(d[key])
                it = QTableWidgetItem(val); it.setTextAlignment(Qt.AlignCenter)
                self.table.setItem(r, c, it)
        self.status.setText(f"اكتمل التصحيح — {len(rows)} ورقة.")

    def export(self):
        if not self.rows:
            QMessageBox.warning(self, "تنبيه", "لا توجد نتائج لتصديرها.")
            return
        p, _ = QFileDialog.getSaveFileName(self, "تصدير النتائج", "OMR_Scores.xlsx", "Excel (*.xlsx)")
        if not p:
            return
        if not p.lower().endswith(".xlsx"):
            p += ".xlsx"
        try:
            import openpyxl
            wb = openpyxl.Workbook(); ws = wb.active; ws.title = "Scores"
            ws.append(["Student ID", "Name", "Score", "Correct", "Total", "Flags"])
            for d in self.rows:
                ws.append([d["id"], d["name"], d["score"], d["correct"], d["total"], d["flags"]])
            wb.save(p)
            QMessageBox.information(self, "تم", f"تم تصدير النتائج:\n{p}")
        except Exception as ex:
            QMessageBox.critical(self, "خطأ", f"تعذّر التصدير:\n{ex}")
