import io, shutil, os

# الملف المضغوط جوه الريبو
os.makedirs('downloads', exist_ok=True)
dst = 'downloads/altawsiyat-2026.pdf'
if not os.path.exists(dst):
    shutil.copy2('/tmp/Recomm26-small.pdf', dst)
print('book size MB:', round(os.path.getsize(dst) / 1e6, 1))

p = '_build_refs.py'
s = io.open(p, encoding='utf-8').read()

old = """rows = []
rows.append('<div class="rf"><b>لجنة مبيدات الآفات الزراعية — وزارة الزراعة واستصلاح الأراضي (مصر)</b>'
            '<p>التوصيات المسجلة ٢٠٢٦ · ٤١٧ صفحة</p>'
            '<p class="meta">المصدر الأساسي لكل المواد الفعالة والمعدلات وفترات الأمان على الموقع</p>'
            '<a class="dl" href="book2026.html">افتح الفهرس</a></div>')"""
assert s.count(old) == 1
new = """rows = []
rows.append('<div class="rf"><b>التوصيات المعتمدة لمكافحة الآفات الزراعية في جمهورية مصر العربية — طبعة ٢٠٢٦</b>'
            '<p>لجنة مبيدات الآفات الزراعية — وزارة الزراعة واستصلاح الأراضي، جمهورية مصر العربية</p>'
            '<p class="meta">إصدار رسمي مجاني · طبعة ٢٠٢٦ · ٤١٧ صفحة · ده المرجع اللي كل جداول المبيدات '
            'والمواد الفعالة والمعدلات وفترات الأمان على الموقع مبنية عليه</p>'
            '<a class="dl" href="downloads/altawsiyat-2026.pdf" download>تحميل الكتاب (٢٣.٩ ميجا)</a> '
            '<a class="dl" style="background:#e7efe7;color:#0b2e22" href="http://www.apc.gov.eg/Files/Releases/Recomm26.pdf" '
            'target="_blank" rel="noopener">النسخة الرسمية الأصلية (٩٢.٨ ميجا)</a>'
            '<a class="dl" style="background:#f1efe7;color:#0b2e22" href="book2026.html">فهرس البيانات</a></div>')"""
s = s.replace(old, new, 1)
io.open(p, 'w', encoding='utf-8').write(s)
print('refs: committee book entry added')
