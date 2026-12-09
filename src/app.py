# -*- coding: utf-8 -*-
"""MJK Systems v2 — main application shell (modern RTL UI)."""
import sys
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QFrame, QLabel,
                             QHBoxLayout, QVBoxLayout, QGridLayout, QPushButton,
                             QStackedWidget, QButtonGroup, QScrollArea, QSizePolicy,
                             QTableWidget, QTableWidgetItem, QHeaderView, QProgressBar)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
import theme, ui_kit as kit

NAV = [
    ("home",      "الرئيسية"),
    ("generator", "مولّد النماذج"),
    ("grading",   "المسح والتصحيح"),
    ("review",    "المراجعة والتصحيح"),
    ("reports",   "التقارير"),
    ("analysis",  "التحليل الذكي"),
    ("cheating",  "كشف الغش"),
    ("forms",     "النماذج الإدارية"),
    ("settings",  "الإعدادات"),
]


class Sidebar(QFrame):
    def __init__(self, on_nav):
        super().__init__()
        self.setObjectName("Sidebar")
        self.setFixedWidth(240)
        v = QVBoxLayout(self); v.setContentsMargins(14, 20, 14, 14); v.setSpacing(6)
        brand = QLabel("MJK Systems"); brand.setObjectName("Brand")
        sub = QLabel("نظام التصحيح وإدارة الامتحانات"); sub.setObjectName("BrandSub")
        sub.setWordWrap(True)
        v.addWidget(brand); v.addWidget(sub)
        self.group = QButtonGroup(self); self.group.setExclusive(True)
        for i, (key, label) in enumerate(NAV):
            b = QPushButton(label); b.setObjectName("NavItem"); b.setCheckable(True)
            b.setCursor(Qt.PointingHandCursor)
            b.clicked.connect(lambda _, idx=i: on_nav(idx))
            self.group.addButton(b, i)
            v.addWidget(b)
            if i == 0: b.setChecked(True)
        v.addStretch(1)
        foot = QLabel("الإصدار 2.0  •  2026"); foot.setObjectName("NavFooter")
        v.addWidget(foot)


class Header(QFrame):
    def __init__(self, university=""):
        super().__init__()
        self.setObjectName("Header"); self.setFixedHeight(84)
        h = QHBoxLayout(self); h.setContentsMargins(28, 14, 28, 14)
        box = QVBoxLayout(); box.setSpacing(2)
        self.title = QLabel("الرئيسية"); self.title.setObjectName("PageTitle")
        self.sub = QLabel("لوحة نظرة عامة"); self.sub.setObjectName("PageSub")
        box.addWidget(self.title); box.addWidget(self.sub)
        h.addLayout(box); h.addStretch(1)
        self.chip = QLabel(); self.chip.setStyleSheet(
            f"background:{theme.PRIMARY_LT}; color:{theme.PRIMARY_DARK};"
            "border-radius:12px; padding:8px 14px; font-weight:700;")
        self.set_university(university)
        h.addWidget(self.chip)

    def set(self, t, s):
        self.title.setText(t); self.sub.setText(s)

    def set_university(self, name):
        name = (name or "").strip()
        self.chip.setText(f"  {name}  " if name else "")
        self.chip.setVisible(bool(name))


def scroll_page(widget):
    sa = QScrollArea(); sa.setWidgetResizable(True); sa.setWidget(widget); return sa


# ---------------- Pages ----------------
def page_home():
    w = QWidget(); v = QVBoxLayout(w); v.setContentsMargins(28, 24, 28, 24); v.setSpacing(18)
    stats = QHBoxLayout(); stats.setSpacing(16)
    stats.addWidget(kit.stat("1,248", "إجمالي الطلاب", theme.PRIMARY))
    stats.addWidget(kit.stat("87%", "نسبة النجاح", theme.SUCCESS))
    stats.addWidget(kit.stat("3", "أزواج مشتبه بها", theme.DANGER))
    stats.addWidget(kit.stat("12", "امتحانات مصححة", theme.ACCENT))
    v.addLayout(stats)

    quick = kit.Card(); quick.add(kit.title("إجراءات سريعة"))
    row = QHBoxLayout(); row.setSpacing(12)
    for t in ["إنشاء نموذج OMR جديد", "بدء مسح وتصحيح", "فتح لوحة التحليل", "كشف الغش"]:
        row.addWidget(kit.ghost_btn(t))
    row.addStretch(1)
    quick.v.addLayout(row)
    v.addWidget(quick)

    recent = kit.Card(); recent.add(kit.title("آخر الامتحانات"))
    t = QTableWidget(4, 4)
    t.setHorizontalHeaderLabels(["الامتحان", "التاريخ", "عدد الطلاب", "المعدل"])
    t.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
    t.verticalHeader().setVisible(False); t.setFixedHeight(190)
    data = [("امتحان منتصف الفصل - أمن سيبراني", "2026-11-20", "210", "78%"),
            ("كويز 2 - شبكات", "2026-11-14", "188", "82%"),
            ("النهائي - قواعد بيانات", "2026-11-02", "240", "71%"),
            ("كويز 1 - برمجة", "2026-10-28", "195", "88%")]
    for r, row_ in enumerate(data):
        for c, val in enumerate(row_):
            it = QTableWidgetItem(val); it.setTextAlignment(Qt.AlignCenter); t.setItem(r, c, it)
    recent.v.addWidget(t)
    v.addWidget(recent)
    v.addStretch(1)
    return scroll_page(w)


def page_generator():
    w = QWidget(); v = QVBoxLayout(w); v.setContentsMargins(28, 24, 28, 24); v.setSpacing(18)
    g = QHBoxLayout(); g.setSpacing(18)

    left = kit.Card(); left.add(kit.title("إعدادات النموذج"))
    left.add(kit.field("عنوان الاختبار", kit.line("مثال: امتحان منتصف الفصل")))
    left.add(kit.field("المادة", kit.line("مثال: أمن سيبراني")))
    r1 = QHBoxLayout()
    r1.addWidget(kit.field("عدد الأسئلة", kit.spin(1, 200, 50)))
    r1.addWidget(kit.field("عدد الخيارات", kit.combo(["2 (صح/خطأ)", "3 (A,B,C)", "4 (A,B,C,D)", "5 (A,B,C,D,E)"])))
    left.v.addLayout(r1)
    r2 = QHBoxLayout()
    r2.addWidget(kit.field("اتجاه الصفحة", kit.combo(["عمودي", "أفقي"])))
    r2.addWidget(kit.field("الدرجة من", kit.spin(1, 100, 100)))
    left.v.addLayout(r2)
    left.add(kit.field("الوضع الهجين (مربع درجة مقالية)", kit.combo(["معطّل", "مفعّل"])))
    btns = QHBoxLayout(); btns.addWidget(kit.primary_btn("إنشاء النموذج PDF")); btns.addWidget(kit.ghost_btn("رفع شعار")); btns.addStretch(1)
    left.v.addLayout(btns)

    right = kit.Card(); right.add(kit.title("معاينة"))
    prev = QLabel("معاينة ورقة الفقاعات\nستظهر هنا")
    prev.setAlignment(Qt.AlignCenter); prev.setMinimumHeight(380)
    prev.setStyleSheet(f"background:{theme.PRIMARY_LT}; border:2px dashed {theme.BORDER};"
                       f"border-radius:12px; color:{theme.TEXT_MUTED}; font-size:14px;")
    right.v.addWidget(prev)

    g.addWidget(left, 1); g.addWidget(right, 1)
    v.addLayout(g); v.addStretch(1)
    return scroll_page(w)


def page_grading():
    w = QWidget(); v = QVBoxLayout(w); v.setContentsMargins(28, 24, 28, 24); v.setSpacing(18)
    steps = kit.Card(); steps.add(kit.title("خطوات التصحيح"))
    for i, s in enumerate(["رفع ملف طلاب Excel (المعرّف، الاسم)", "اختيار قالب OMR ومفتاح الإجابة",
                           "مسح الأوراق (NAPS2) أو رفع PDF", "بدء التصحيح الآلي"], 1):
        row = QHBoxLayout()
        num = QLabel(str(i)); num.setFixedSize(30, 30); num.setAlignment(Qt.AlignCenter)
        num.setStyleSheet(f"background:{theme.PRIMARY}; color:white; border-radius:15px; font-weight:800;")
        lab = QLabel(s); lab.setStyleSheet(f"font-size:14px; color:{theme.TEXT};")
        row.addWidget(num); row.addWidget(lab); row.addStretch(1)
        steps.v.addLayout(row)
    v.addWidget(steps)
    prog = kit.Card(); prog.add(kit.title("التقدّم"))
    pb = QProgressBar(); pb.setValue(64); prog.v.addWidget(pb)
    prog.add(QLabel("جارٍ تصحيح الصفحة 134 من 210…"))
    btns = QHBoxLayout(); btns.addWidget(kit.primary_btn("بدء التصحيح")); btns.addWidget(kit.ghost_btn("وضع الماسح")); btns.addStretch(1)
    prog.v.addLayout(btns)
    v.addWidget(prog); v.addStretch(1)
    return scroll_page(w)


def page_settings():
    w = QWidget(); v = QVBoxLayout(w); v.setContentsMargins(28, 24, 28, 24); v.setSpacing(18)
    g = QHBoxLayout(); g.setSpacing(18)
    ar = kit.Card(); ar.add(kit.title("البيانات بالعربية (للنماذج والملصقات)"))
    ar.add(kit.field("اسم الجامعة", kit.line(text="جامعة بغداد")))
    ar.add(kit.field("اسم الكلية", kit.line(text="كلية العلوم")))
    ar.add(kit.field("اسم القسم", kit.line(text="قسم الأمن السيبراني")))
    ar.add(kit.field("الفصل الدراسي", kit.line(text="الفصل الدراسي الأول")))
    en = kit.Card(); en.add(kit.title("English Details (OMR Sheet)"))
    en.add(kit.field("University", kit.line(text="University of Baghdad")))
    en.add(kit.field("College", kit.line(text="College of Science")))
    en.add(kit.field("Department", kit.line(text="Cybersecurity Dept.")))
    en.add(kit.field("Academic Year", kit.line(text="2025-2026")))
    g.addWidget(ar, 1); g.addWidget(en, 1)
    v.addLayout(g)
    logo = kit.Card(); logo.add(kit.title("الشعار الرسمي"))
    lr = QHBoxLayout(); lr.addWidget(kit.ghost_btn("رفع الشعار"));
    st = QLabel("لم يتم اختيار شعار"); st.setStyleSheet(f"color:{theme.TEXT_MUTED};")
    lr.addWidget(st); lr.addStretch(1); logo.v.addLayout(lr)
    v.addWidget(logo)
    save = QHBoxLayout(); save.addStretch(1); save.addWidget(kit.primary_btn("حفظ الإعدادات")); v.addLayout(save)
    v.addStretch(1)
    return scroll_page(w)


def placeholder(name):
    w = QWidget(); v = QVBoxLayout(w); v.setContentsMargins(28, 24, 28, 24)
    c = kit.Card(); c.add(kit.title(name)); c.add(QLabel("هذه الصفحة قيد البناء ضمن المرحلة القادمة."))
    v.addWidget(c); v.addStretch(1); return scroll_page(w)


SUBTITLES = {
    "home": "لوحة نظرة عامة", "generator": "إنشاء أوراق فقاعات قابلة للطباعة",
    "grading": "مسح الأوراق وتصحيحها آلياً", "review": "مراجعة وتعديل الدرجات",
    "reports": "تقارير الطلاب والنتائج", "analysis": "تحليل أداء الاختبار",
    "cheating": "رصد التشابه والأخطاء المشتركة", "forms": "حضور، غياب، خرائط جلوس، ملصقات",
    "settings": "بيانات الجامعة والشعار",
}


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("MJK Systems v2")
        self.resize(1200, 760)
        root = QWidget(); root.setObjectName("Root"); self.setCentralWidget(root)
        h = QHBoxLayout(root); h.setContentsMargins(0, 0, 0, 0); h.setSpacing(0)
        self.sidebar = Sidebar(self.navigate)
        content = QWidget(); cv = QVBoxLayout(content); cv.setContentsMargins(0, 0, 0, 0); cv.setSpacing(0)
        from core import settings_store
        _s = settings_store.load()
        self.header = Header(university=_s.get("university_ar") or _s.get("university_en", ""))
        self.stack = QStackedWidget()
        from pages.settings_page import SettingsPage
        from pages.generator_page import GeneratorPage
        from pages.grading_page import GradingPage
        self.settings_page = SettingsPage(on_saved=self._on_settings_saved)
        pages = {"home": page_home(),
                 "generator": GeneratorPage(settings_provider=self.settings_page.current),
                 "grading": GradingPage(),
                 "settings": self.settings_page}
        self.keys = []
        for key, label in NAV:
            self.stack.addWidget(pages.get(key) or placeholder(label))
            self.keys.append(key)
        cv.addWidget(self.header); cv.addWidget(self.stack, 1)
        h.addWidget(self.sidebar); h.addWidget(content, 1)  # sidebar on the right (RTL: first = rightmost)

    def _on_settings_saved(self, data):
        self.header.set_university(data.get("university_ar") or data.get("university_en", ""))

    def navigate(self, idx):
        self.stack.setCurrentIndex(idx)
        key, label = NAV[idx]
        self.header.set(label, SUBTITLES.get(key, ""))


def build_app():
    app = QApplication.instance() or QApplication(sys.argv)
    app.setLayoutDirection(Qt.RightToLeft)
    f = QFont("Noto Sans Arabic", 10); app.setFont(f)
    app.setStyleSheet(theme.stylesheet())
    return app


if __name__ == "__main__":
    app = build_app()
    win = MainWindow(); win.show()
    sys.exit(app.exec_())
