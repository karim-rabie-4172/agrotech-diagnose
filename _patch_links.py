# -*- coding: utf-8 -*-
import io, json

GROUPS_HTML = '''<h2 class="gh" id="groups">مجاميع المبيدات الكيميائية <span>68 مجموعة</span></h2><p class="lead" style="margin-top:-4px">كل نظام ليه صفحته: كل مجموعة برقمها ولونها، وجوّاها شرح طريقة العمل والعائلات الكيميائية والمواد الفعالة والمستحضرات المسجّلة والمحاصيل والأهداف وخطر المقاومة.</p><div class="grid">
<div class="bk"><div class="ic" style="background:#2f6d3a;color:#fff">HRAC</div><div class="bd"><b>مجاميع HRAC — مقاومة الحشائش</b><p>مجاميع مقاومة الحشائش للأعشاب حسب موقع التأثير، بالكود الجديد والقديم.</p><p class="meta">13 مجموعة · صفحة لكل مجموعة</p><a class="dl" href="hrac.html">افتح الصفحة</a></div></div>
<div class="bk"><div class="ic" style="background:#1f4e79;color:#fff">FRAC</div><div class="bd"><b>مجاميع FRAC — مقاومة الفطريات</b><p>مجاميع مقاومة الفطريات للأمراض الفطرية وبيان طريقة العمل وكل مادة فعالة.</p><p class="meta">25 مجموعة · صفحة لكل مجموعة</p><a class="dl" href="frac.html">افتح الصفحة</a></div></div>
<div class="bk"><div class="ic" style="background:#8a4b1e;color:#fff">IRAC</div><div class="bd"><b>مجاميع IRAC — مقاومة الحشرات والأكاروس</b><p>مجاميع مقاومة الحشرات والأكاروس والنيماتودا حسب طريقة التأثير.</p><p class="meta">30 مجموعة · صفحة لكل مجموعة</p><a class="dl" href="irac.html">افتح الصفحة</a></div></div>
</div>
'''

# 1) books.html
h = io.open('books.html', encoding='utf-8').read()
anchor = '<p class="lead">كتب وملخصات وأدلة زراعة وكروت رش جاهزة للتحميل. كل ملف مفتوح ومجاني.</p>\n'
assert h.count(anchor) == 1, h.count(anchor)
if 'id="groups"' not in h:
    h = h.replace(anchor, anchor + GROUPS_HTML)
    io.open('books.html', 'w', encoding='utf-8').write(h)
    print('books.html patched')
else:
    print('books.html already has groups section')

# 2) _build_books.py so a rebuild keeps it
b = io.open('_build_books.py', encoding='utf-8').read()
old = "page = HTML.replace('__CARDS__', '\\n'.join(CARDS) + '\\n' + refs)"
new = ("GROUPS = %r\n"
       "page = HTML.replace('__CARDS__', GROUPS + '\\n'.join(CARDS) + '\\n' + refs)") % GROUPS_HTML
assert b.count(old) == 1
if 'GROUPS = ' not in b:
    b = b.replace(old, new)
    io.open('_build_books.py', 'w', encoding='utf-8').write(b)
    print('_build_books.py patched')
else:
    print('_build_books.py already patched')

# 3) sitemap: 3 index pages only (not the 68 group pages)
s = io.open('sitemap.xml', encoding='utf-8').read()
base = 'https://karim-rabie-4172.github.io/agrotech-diagnose/'
rows = ''
for p in ('hrac.html', 'frac.html', 'irac.html'):
    if base + p not in s:
        rows += '  <url><loc>%s%s</loc><lastmod>2026-12-13</lastmod><changefreq>monthly</changefreq><priority>0.7</priority></url>\n' % (base, p)
if rows:
    s = s.replace('</urlset>', rows + '</urlset>')
    io.open('sitemap.xml', 'w', encoding='utf-8').write(s)
    print('sitemap patched with 3 index pages')
else:
    print('sitemap already has the 3 index pages')
print('sitemap urls:', s.count('<url>'))
