# -*- coding: utf-8 -*-
"""قسم «شروح المجاميع» في books.html: 3 كتب PDF + 3 بوسترات."""
import io, os, shutil

SRC = '/downloads/'
FILES = [
    ('HRAC-2026-ar-v4-8422016d.pdf', 'shuruh-hrac-2026.pdf'),
    ('FRAC-2026-ar-v4-766678dc.pdf', 'shuruh-frac-2026.pdf'),
    ('IRAC-2026-ar-v4-d9602629.pdf', 'shuruh-irac-2026.pdf'),
    ('poster-hrac-v5-1d2a1a45.png', 'poster-hrac-2026.png'),
    ('poster-frac-v5-5176a1f7.png', 'poster-frac-2026.png'),
    ('poster-irac-v5-dd69f2ac.png', 'poster-irac-2026.png'),
]
os.makedirs('downloads', exist_ok=True)
for a, b in FILES:
    shutil.copy2(SRC + a, 'downloads/' + b)
    print('copied', b, round(os.path.getsize('downloads/' + b) / 1048576, 1), 'MB')

EXPLAIN = '''<h2 class="gh" id="explanations">شروح المجاميع <span>6 ملف</span></h2><p class="lead" style="margin-top:-4px">ثلاثة كتب عربية بتشرح كل مجموعة كيميائية لوحدها (طريقة التأثير، المواد الفعالة، المستحضرات المسجّلة في التوصيات ٢٠٢٦، المحاصيل، الأهداف، خطر المقاومة)، وتلات بوسترات ملخّصة للطباعة.</p><div class="grid">
<div class="bk"><div class="ic">PDF</div><div class="bd"><b>مجاميع HRAC ٢٠٢٦ — مقاومة الحشائش</b><p>شرح ١٣ مجموعة حشائش: طريقة التأثير، المواد الفعالة، المستحضرات المسجّلة، الحشائش المستهدفة، خطر المقاومة.</p><p class="meta">9 صفحات · 6.5 ميجا · طبعة ديسمبر ٢٠٢٦</p><a class="dl" href="downloads/shuruh-hrac-2026.pdf" download>تحميل الكتاب</a></div></div>
<div class="bk"><div class="ic">PDF</div><div class="bd"><b>مجاميع FRAC ٢٠٢٦ — مقاومة الفطريات</b><p>شرح ٢٥ كود فراك: طريقة التأثير، المواد الفعالة، المستحضرات المسجّلة، الأمراض المستهدفة، خطر المقاومة.</p><p class="meta">16 صفحة · 6.8 ميجا · طبعة ديسمبر ٢٠٢٦</p><a class="dl" href="downloads/shuruh-frac-2026.pdf" download>تحميل الكتاب</a></div></div>
<div class="bk"><div class="ic">PDF</div><div class="bd"><b>مجاميع IRAC ٢٠٢٦ — مقاومة الحشرات والأكاروس</b><p>شرح ٣٠ مجموعة إيراك: طريقة التأثير، المواد الفعالة، المستحضرات المسجّلة، الآفات المستهدفة، إدارة المقاومة.</p><p class="meta">18 صفحة · 11 ميجا · طبعة ديسمبر ٢٠٢٦</p><a class="dl" href="downloads/shuruh-irac-2026.pdf" download>تحميل الكتاب</a></div></div>
</div>
<div class="grid" style="margin-top:10px">
<div class="bk" style="display:block"><a href="downloads/poster-hrac-2026.png" target="_blank" rel="noopener"><img src="downloads/poster-hrac-2026.png" width="2480" height="4031" alt="بوستر مجاميع HRAC ٢٠٢٦" style="width:100%;height:auto;border-radius:10px;display:block" loading="lazy" decoding="async"></a><b style="display:block;margin-top:8px">بوستر HRAC — ١٣ مجموعة</b><p class="meta">صورة بعرض ٢٤٨٠ بكسل · دوس على البوستر يفتح بحجمه الكامل</p><a class="dl" href="downloads/poster-hrac-2026.png" download>تحميل البوستر</a></div>
<div class="bk" style="display:block"><a href="downloads/poster-frac-2026.png" target="_blank" rel="noopener"><img src="downloads/poster-frac-2026.png" width="2480" height="3055" alt="بوستر مجاميع FRAC ٢٠٢٦" style="width:100%;height:auto;border-radius:10px;display:block" loading="lazy" decoding="async"></a><b style="display:block;margin-top:8px">بوستر FRAC — ٢٥ كود</b><p class="meta">صورة بعرض ٢٤٨٠ بكسل · دوس على البوستر يفتح بحجمه الكامل</p><a class="dl" href="downloads/poster-frac-2026.png" download>تحميل البوستر</a></div>
<div class="bk" style="display:block"><a href="downloads/poster-irac-2026.png" target="_blank" rel="noopener"><img src="downloads/poster-irac-2026.png" width="2480" height="3247" alt="بوستر مجاميع IRAC ٢٠٢٦" style="width:100%;height:auto;border-radius:10px;display:block" loading="lazy" decoding="async"></a><b style="display:block;margin-top:8px">بوستر IRAC — ٣٠ مجموعة</b><p class="meta">صورة بعرض ٢٤٨٠ بكسل · دوس على البوستر يفتح بحجمه الكامل</p><a class="dl" href="downloads/poster-irac-2026.png" download>تحميل البوستر</a></div>
</div>
'''

h = io.open('books.html', encoding='utf-8').read()
anchor = '<h2 class="gh" id="groups">'
assert h.count(anchor) == 1
if 'id="explanations"' not in h:
    h = h.replace(anchor, EXPLAIN + anchor)
    io.open('books.html', 'w', encoding='utf-8').write(h)
    print('books.html: explanations section added')
else:
    print('books.html: already has explanations')

b = io.open('_build_books.py', encoding='utf-8').read()
old = "page = HTML.replace('__CARDS__', GROUPS + "
assert b.count(old) == 1
if 'EXPLAIN = ' not in b:
    b = b.replace(old, "EXPLAIN = %r\n" % EXPLAIN + "page = HTML.replace('__CARDS__', EXPLAIN + GROUPS + ")
    io.open('_build_books.py', 'w', encoding='utf-8').write(b)
    print('_build_books.py patched')
else:
    print('_build_books.py already patched')
