#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يبني صفحة الكتب: books.html + ينسخ الملفات المختارة لمجلد downloads/."""
import io, json, os, re, shutil, subprocess

CROPS = json.load(io.open('data/crops.json', encoding='utf-8'))
KEY2AR = {c['key']: c['name'] for c in CROPS}
KEY2AR.update({'vegetables': 'الخضروات', 'ref-frac': 'مجموعات FRAC', 'section-diseases': 'أمراض المحاصيل',
               'section-products': 'المستحضرات', 'annex': '', 'disease': ''})

OUT_DIR = 'downloads'
os.makedirs(OUT_DIR, exist_ok=True)

pdfs = sorted(f for f in os.listdir('pdf') if f.lower().endswith('.pdf'))


def pages(p):
    try:
        out = subprocess.run(['pdfinfo', p], capture_output=True, text=True, timeout=20).stdout
        m = re.search(r'Pages:\s+(\d+)', out)
        return int(m.group(1)) if m else 0
    except Exception:
        return 0


def title_for(fn):
    base = fn[:-4]
    if base.startswith('section-diseases'):
        return 'ملخص كتاب أمراض المحاصيل', 'ملخص عربي لأمراض المحاصيل وأعراضها وطرق مكافحتها من بيانات الموقع.'
    if base.startswith('section-products'):
        return 'ملخص المستحضرات المسجّلة', 'ملخص عربي للمستحضرات والمواد الفعالة والمعدلات المسجّلة.'
    if base.startswith('vegetables-110'):
        return 'كتاب الخضروات — 110', 'مرجع الخضروات: الأمراض والآفات والمكافحة.'
    if base.startswith('ref-frac'):
        return 'مرجع مجموعات FRAC', 'تصنيف مجموعات FRAC للمبيدات الفطرية ورمز كل مجموعة.'
    m = re.match(r'(.+?)-guide-(\d+)$', base)
    if m:
        k = m.group(1)
        nm = KEY2AR.get(k, '')
        if not nm:
            return 'دليل زراعة', 'دليل زراعة وإنتاج: العروات والمواعيد، التغذية والري، وأهم الأمراض والآفات.'
        return 'دليل زراعة %s' % nm, 'دليل زراعة وإنتاج %s: العروات والمواعيد، التغذية والري، وأهم الأمراض والآفات.' % nm
    m = re.match(r'spray-card-(.+)$', base)
    if m:
        k = m.group(1)
        nm = KEY2AR.get(k, '')
        if not nm:
            return 'كارت رش', 'كارت خلط ورجعة الرش: الترتيب والتحذيرات.'
        return 'كارت رش %s' % nm, 'كارت خلط ورجعة الرش لمحصول %s: الترتيب والتحذيرات.' % nm
    return base.replace('-', ' '), ''


groups = [
    ('ملخصات الكتب', lambda b: b.startswith('section-')),
    ('أدلة الزراعة', lambda b: '-guide-' in b),
    ('كروت الرش والخلط', lambda b: b.startswith('spray-card-')),
    ('مراجع', lambda b: b.startswith(('vegetables-110', 'ref-frac'))),
]

items = []
total = 0
for fn in pdfs:
    src = os.path.join('pdf', fn)
    b = fn[:-4]
    if not any(g[1](b) for g in groups):
        continue
    t, d = title_for(fn)
    npages = pages(src)
    sz = os.path.getsize(src)
    dst = os.path.join(OUT_DIR, fn)
    if not os.path.exists(dst) or os.path.getsize(dst) != sz:
        shutil.copy2(src, dst)
    total += sz
    items.append({'fn': fn, 't': t, 'd': d, 'p': npages, 's': sz,
                  'g': next(g[0] for g in groups if g[1](b))})

print('files:', len(items), '| total MB: %.1f' % (total / 1e6))

CARDS = []
for gname, _ in groups:
    grp = [i for i in items if i['g'] == gname]
    if not grp:
        continue
    CARDS.append('<h2 class="gh">%s <span>%d ملف</span></h2><div class="grid">' % (gname, len(grp)))
    for i in grp:
        CARDS.append(
            '<div class="bk"><div class="ic">PDF</div><div class="bd">'
            '<b>%s</b><p>%s</p><p class="meta">%s · %.1f ميجا</p>'
            '<a class="dl" href="downloads/%s" download>تحميل</a>'
            '</div></div>' % (
                i['t'], i['d'], ('%d صفحة' % i['p']) if i['p'] else 'PDF', i['s'] / 1e6, i['fn']))
    CARDS.append('</div>')

HTML = '''<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>الكتب والملفات — اجرو تيك جروب</title>
<meta name="description" content="كتب وملخصات وأدلة زراعة وكروت رش جاهزة للتحميل من اجرو تيك جروب.">
<link rel="manifest" href="/agrotech-diagnose/manifest.json?v=570">
<link rel="icon" href="/agrotech-diagnose/favicon-2026.ico?v=570" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="/agrotech-diagnose/icons/agrotech-32-2026.png?v=570">
<link rel="apple-touch-icon" sizes="180x180" href="/agrotech-diagnose/icons/agrotech-180-2026.png?v=570">
<link href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;700;900&display=swap" rel="stylesheet">
<style>
*{box-sizing:border-box}
body{margin:0;background:#f7f4ec;color:#0b2e22;font-family:Cairo,system-ui,-apple-system,"Segoe UI",sans-serif;line-height:1.7}
a{color:inherit}
.w{max-width:900px;margin:0 auto;padding:0 14px}
header{background:#0b2e22;color:#f4e4b6;padding:16px 0}
header .w{display:flex;align-items:center;justify-content:space-between;gap:10px}
header b{font-size:17px;color:#fff}
header a{color:#f4e4b6;font-weight:800;font-size:13px;text-decoration:none;border:1.5px solid #2c5a48;border-radius:999px;padding:7px 13px}
h1{font-size:22px;margin:18px 0 6px}
.lead{margin:0 0 16px;color:#4d6156;font-size:14px}
.gh{font-size:16px;margin:22px 0 10px;display:flex;align-items:center;gap:8px}
.gh span{font-size:12px;font-weight:800;background:#e7efe7;color:#2c5a48;border-radius:999px;padding:2px 10px}
.grid{display:grid;grid-template-columns:minmax(0,1fr);gap:10px}
@media(min-width:680px){.grid{grid-template-columns:1fr 1fr}}
.rf{background:#fff;border:1.5px solid #e3ddcc;border-radius:16px;padding:12px 13px}
.rf b{display:block;font-size:14px;line-height:1.55;margin-bottom:3px}
.rf p{margin:0 0 4px;font-size:12.5px;color:#4d6156}
.nolink{display:inline-block;margin-top:4px;font-size:11.5px;font-weight:800;color:#8a8f88;background:#f1efe7;border-radius:999px;padding:5px 11px}
.bk{display:flex;gap:11px;background:#fff;border:1.5px solid #e3ddcc;border-radius:16px;padding:11px}
.ic{flex:0 0 46px;height:58px;border-radius:9px;background:#0b2e22;color:#f4e4b6;display:flex;align-items:center;justify-content:center;font-size:12px;font-weight:900;letter-spacing:.5px}
.bd{min-width:0;flex:1}
.bd b{display:block;font-size:14.5px;margin-bottom:2px}
.bd p{margin:0 0 4px;font-size:12.5px;color:#4d6156}
.meta{font-size:11.5px;color:#7a8a80;font-weight:700}
.dl{display:inline-block;margin-top:6px;background:#c8a24a;color:#1d1503;font-weight:900;font-size:12.5px;border-radius:999px;padding:6px 14px;text-decoration:none}
footer{background:#0b2e22;color:#f4e4b6;padding:18px 0;font-size:12.5px;text-align:center;margin-top:26px}
footer b{color:#fff}
</style>
</head>
<body>
<header><div class="w"><b>اجرو تيك جروب</b><a href="index.html">الرئيسية</a></div></header>
<main><div class="w">
<h1>الكتب والملفات</h1>
<p class="lead">كتب وملخصات وأدلة زراعة وكروت رش جاهزة للتحميل. كل ملف مفتوح ومجاني.</p>
__CARDS__
</div></main>
<footer><div class="w">اجرو تيك جروب — <b>م. كريم ربيع</b></div></footer>
</body>
</html>
'''

refs = ''
try:
    refs = io.open('/tmp/refs_section.html', encoding='utf-8').read()
except Exception:
    refs = ''
GROUPS = '<h2 class="gh" id="groups">مجاميع المبيدات الكيميائية <span>68 مجموعة</span></h2><p class="lead" style="margin-top:-4px">كل نظام ليه صفحته: كل مجموعة برقمها ولونها، وجوّاها شرح طريقة العمل والعائلات الكيميائية والمواد الفعالة والمستحضرات المسجّلة والمحاصيل والأهداف وخطر المقاومة.</p><div class="grid">\n<div class="bk"><div class="ic" style="background:#2f6d3a;color:#fff">HRAC</div><div class="bd"><b>مجاميع HRAC — مقاومة الحشائش</b><p>مجاميع مقاومة الحشائش للأعشاب حسب موقع التأثير، بالكود الجديد والقديم.</p><p class="meta">13 مجموعة · صفحة لكل مجموعة</p><a class="dl" href="hrac.html">افتح الصفحة</a></div></div>\n<div class="bk"><div class="ic" style="background:#1f4e79;color:#fff">FRAC</div><div class="bd"><b>مجاميع FRAC — مقاومة الفطريات</b><p>مجاميع مقاومة الفطريات للأمراض الفطرية وبيان طريقة العمل وكل مادة فعالة.</p><p class="meta">25 مجموعة · صفحة لكل مجموعة</p><a class="dl" href="frac.html">افتح الصفحة</a></div></div>\n<div class="bk"><div class="ic" style="background:#8a4b1e;color:#fff">IRAC</div><div class="bd"><b>مجاميع IRAC — مقاومة الحشرات والأكاروس</b><p>مجاميع مقاومة الحشرات والأكاروس والنيماتودا حسب طريقة التأثير.</p><p class="meta">30 مجموعة · صفحة لكل مجموعة</p><a class="dl" href="irac.html">افتح الصفحة</a></div></div>\n</div>\n'
EXPLAIN = '<h2 class="gh" id="explanations">شروح المجاميع <span>6 ملف</span></h2><p class="lead" style="margin-top:-4px">ثلاثة كتب عربية بتشرح كل مجموعة كيميائية لوحدها (طريقة التأثير، المواد الفعالة، المستحضرات المسجّلة في التوصيات ٢٠٢٦، المحاصيل، الأهداف، خطر المقاومة)، وتلات بوسترات ملخّصة للطباعة.</p><div class="grid">\n<div class="bk"><div class="ic">PDF</div><div class="bd"><b>مجاميع HRAC ٢٠٢٦ — مقاومة الحشائش</b><p>شرح ١٣ مجموعة حشائش: طريقة التأثير، المواد الفعالة، المستحضرات المسجّلة، الحشائش المستهدفة، خطر المقاومة.</p><p class="meta">9 صفحات · 6.5 ميجا · طبعة ديسمبر ٢٠٢٦</p><a class="dl" href="downloads/shuruh-hrac-2026.pdf" download>تحميل الكتاب</a></div></div>\n<div class="bk"><div class="ic">PDF</div><div class="bd"><b>مجاميع FRAC ٢٠٢٦ — مقاومة الفطريات</b><p>شرح ٢٥ كود فراك: طريقة التأثير، المواد الفعالة، المستحضرات المسجّلة، الأمراض المستهدفة، خطر المقاومة.</p><p class="meta">16 صفحة · 6.8 ميجا · طبعة ديسمبر ٢٠٢٦</p><a class="dl" href="downloads/shuruh-frac-2026.pdf" download>تحميل الكتاب</a></div></div>\n<div class="bk"><div class="ic">PDF</div><div class="bd"><b>مجاميع IRAC ٢٠٢٦ — مقاومة الحشرات والأكاروس</b><p>شرح ٣٠ مجموعة إيراك: طريقة التأثير، المواد الفعالة، المستحضرات المسجّلة، الآفات المستهدفة، إدارة المقاومة.</p><p class="meta">18 صفحة · 11 ميجا · طبعة ديسمبر ٢٠٢٦</p><a class="dl" href="downloads/shuruh-irac-2026.pdf" download>تحميل الكتاب</a></div></div>\n</div>\n<div class="grid" style="margin-top:10px">\n<div class="bk" style="display:block"><a href="downloads/poster-hrac-2026.png" target="_blank" rel="noopener"><img src="downloads/poster-hrac-2026.png" width="2480" height="4031" alt="بوستر مجاميع HRAC ٢٠٢٦" style="width:100%;height:auto;border-radius:10px;display:block" loading="lazy" decoding="async"></a><b style="display:block;margin-top:8px">بوستر HRAC — ١٣ مجموعة</b><p class="meta">صورة بعرض ٢٤٨٠ بكسل · دوس على البوستر يفتح بحجمه الكامل</p><a class="dl" href="downloads/poster-hrac-2026.png" download>تحميل البوستر</a></div>\n<div class="bk" style="display:block"><a href="downloads/poster-frac-2026.png" target="_blank" rel="noopener"><img src="downloads/poster-frac-2026.png" width="2480" height="3055" alt="بوستر مجاميع FRAC ٢٠٢٦" style="width:100%;height:auto;border-radius:10px;display:block" loading="lazy" decoding="async"></a><b style="display:block;margin-top:8px">بوستر FRAC — ٢٥ كود</b><p class="meta">صورة بعرض ٢٤٨٠ بكسل · دوس على البوستر يفتح بحجمه الكامل</p><a class="dl" href="downloads/poster-frac-2026.png" download>تحميل البوستر</a></div>\n<div class="bk" style="display:block"><a href="downloads/poster-irac-2026.png" target="_blank" rel="noopener"><img src="downloads/poster-irac-2026.png" width="2480" height="3247" alt="بوستر مجاميع IRAC ٢٠٢٦" style="width:100%;height:auto;border-radius:10px;display:block" loading="lazy" decoding="async"></a><b style="display:block;margin-top:8px">بوستر IRAC — ٣٠ مجموعة</b><p class="meta">صورة بعرض ٢٤٨٠ بكسل · دوس على البوستر يفتح بحجمه الكامل</p><a class="dl" href="downloads/poster-irac-2026.png" download>تحميل البوستر</a></div>\n</div>\n'
page = HTML.replace('__CARDS__', EXPLAIN + GROUPS + '\n'.join(CARDS) + '\n' + refs)
io.open('books.html', 'w', encoding='utf-8').write(page)
print('books.html written: %d bytes' % len(page))
print('groups:', {g: sum(1 for i in items if i['g'] == g) for g, _ in groups})
