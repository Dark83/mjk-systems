# MJK Systems v2

نظام تصحيح أوراق الامتحانات بنظام الفقاعات (OMR) وإدارة الامتحانات — إعادة بناء محدّثة بواجهة عصرية.

An OMR (bubble-sheet) exam grading and management system — modernized rebuild with a clean RTL PyQt5 interface.

## التشغيل من المصدر / Run from source
```bash
pip install -r requirements.txt
python src/main.py
```

## بناء ملف exe على ويندوز / Build the Windows exe
- **تلقائياً**: كل دفع إلى الفرع `main` يبني الـ exe عبر GitHub Actions. حمّله من تبويب Actions ← آخر تشغيل ← Artifacts.
- **يدوياً**: شغّل `build_windows.bat` على جهاز ويندوز، وستجد الملف في `dist\MJK_Systems.exe`.

## الميزات / Features
- مولّد نماذج OMR (2/3/4/5 خيارات + صح/خطأ + وضع هجين مقالي)
- مسح وتصحيح آلي (OpenCV)
- مراجعة وتصحيح يدوي للدرجات
- تقارير PDF و Excel
- لوحة تحليل ذكية (صعوبة، تمييز، توزيع الدرجات)
- كشف الغش
- نماذج إدارية (حضور، غياب، خرائط جلوس، ملصقات)
- إعدادات (عربي + إنجليزي + شعار)
