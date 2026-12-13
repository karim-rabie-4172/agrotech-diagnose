# -*- coding: utf-8 -*-
"""صفحة القوارض (الفئران) — من بيانات الموقع + توصيات اللجنة (ص 265-266، الملحق الرابع 366-370)."""
import json, io, html

R = [x for x in json.load(io.open('data/extra-pests.json', encoding='utf-8')) if x['id'] == 'rodents'][0]
esc = lambda t: html.escape(str(t or ''))


def paras(t):
    t = (t or '').strip()
    return ''.join('<p>%s</p>' % esc(x.strip()) for x in t.split('\n') if x.strip())


prod_rows = ''.join(
    '<tr><td data-l="المستحضر"><b>%s</b> <span class="t-comp">%s</span></td><td data-l="المادة الفعالة">%s</td>'
    '<td data-l="المعدل">%s</td><td data-l="التصنيف">%s</td></tr>' % (
        esc(p.get('trade')), esc(p.get('form')), esc(p.get('active')), esc(p.get('rate')), esc(p.get('note')))
    for p in R.get('products') or [])

acts = ''.join('<li>%s</li>' % esc(a) for a in R.get('actives') or [])
srcs = ''.join('<li>%s — %s%s</li>' % (esc(s.get('title')), esc(s.get('publisher') or ''),
                                        (' — ص ' + esc(s.get('page'))) if s.get('page') else '')
               for s in R.get('sources') or [])

PAGE = '''<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>القوارض (الفئران والجرذان) — مكافحة الفئران في الحقل والمخزن | اجرو تيك جروب</title>
<meta name="description" content="القوارض: الأنواع، مظهر الإصابة وعلامات الاستدلال، الوقاية في الحقل والمنشآت، والطعوم السامة المعتمدة لمكافحة الفئران بالمعدلات وأرقام التسجيل — م. كريم ربيع.">
<link rel="stylesheet" href="fonts/cairo.css?v=573">
<style>
:root{--a:#6d4c41;--ink:#2a1d18;--paper:#fffaf4;--line:rgba(42,29,24,.14);--green:#0b2e22;--gold:#c8a24a}
*{box-sizing:border-box}
body{margin:0;background:#fbf3ea;color:var(--ink);font-family:'Cairo',system-ui,Tahoma,sans-serif;font-weight:600;line-height:1.85;font-size:17px}
a{color:var(--green)}
.w{max-width:960px;margin:0 auto;padding:0 16px}
header.h{background:var(--green);color:#f4e4b6;padding:12px 0}
header.h .w{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap}
header.h a{color:#f4e4b6;text-decoration:none;font-weight:900;font-size:14px}
.hero{position:relative;background:#123a2b;color:#fff6ee;overflow:hidden}
.hero img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:.55}
.hero .in{position:relative;padding:26px 0 22px;background:linear-gradient(180deg,rgba(10,30,22,.55),rgba(10,30,22,.86))}
.kick{display:inline-flex;align-items:center;gap:6px;background:var(--a);color:#fff;border-radius:999px;padding:3px 12px;font-size:12.5px;font-weight:900}
h1{margin:8px 0 6px;font-size:26px;line-height:1.35}
.hero p{margin:0;color:#e8ded6;font-size:14.5px}
.facts{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:14px 0 0}
@media(min-width:700px){.facts{grid-template-columns:repeat(4,1fr)}}
.f{background:rgba(0,0,0,.35);border:1px solid rgba(255,255,255,.16);border-radius:14px;padding:9px 11px}
.f b{display:block;font-size:15px;color:#fff}
.f span{font-size:11.5px;color:#d6cfc8}
section.s{padding:22px 0 4px}
section.s h2{margin:0 0 8px;font-size:19px;color:var(--green);display:flex;align-items:center;gap:8px}
section.s h2:before{content:"";width:6px;height:19px;border-radius:3px;background:var(--a);display:inline-block}
p{margin:0 0 9px}
.muted{color:#7b6a62;font-size:14px}
.card{background:var(--paper);border:1.5px solid var(--line);border-radius:16px;padding:14px;box-shadow:0 6px 16px rgba(42,29,24,.06)}
.tw{overflow-x:auto;background:var(--paper);border:1.5px solid var(--line);border-radius:16px}
table.t{width:100%;border-collapse:collapse;font-size:13px;min-width:520px}
table.t th{background:#f2e7dc;color:#4a2f22;font-size:12px;padding:9px;text-align:right;white-space:nowrap}
table.t td{padding:9px;border-top:1px solid rgba(42,29,24,.08);vertical-align:top}
.t-comp{display:inline-block;font-size:11px;color:#6b5a52}
ul.acts{margin:0;padding-inline-start:20px}
.nav-links{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0 0}
.nav-links a{background:var(--green);color:#f4e4b6;border-radius:12px;padding:9px 13px;font-size:13.5px;font-weight:800;text-decoration:none}
.sign{margin:26px 0 8px;padding:16px;border-radius:16px;background:linear-gradient(135deg,var(--green),#17553c);color:#f4e4b6;display:flex;justify-content:space-between;gap:10px;align-items:center}
.sign b{font-size:16px}
.sign span{font-size:12.5px;color:#cfe0d4;display:block}
footer{background:var(--green);color:#cfe0d4;margin-top:24px;padding:18px 0;font-size:13px}
footer a{color:#c8a24a;text-decoration:none;margin-inline-end:10px}
</style>
</head>
<body>
<header class="h"><div class="w">
  <a href="index.html">اجرو تيك جروب</a>
  <nav><a href="crops.html">المحاصيل</a> <a href="diseases-index.html">فهرس الأمراض</a> <a href="photos.html">المعرض</a><a href="videos.html">الفيديوهات</a> <a href="guide.html">دليل المبيدات</a></nav>
</div></header>

<div class="hero">@@img@@<div class="in"><div class="w">
  <span class="kick">🐀 آفة حيوانية</span>
  <h1>القوارض (الفئران والجرذان)</h1>
  <p>الجرذ النرويجي وجرذ السقف والفأر المنزلي والجرذ النيلي — ضررها في الحقل والمخزن والمنزل، وطعومها المعتمدة.</p>
  <div class="facts">@@facts@@</div>
</div></div></div>

<div class="w">
  <section class="s"><h2>الأنواع والاسم العلمي</h2><div class="card">
    <p><b>@@sci@@</b></p>
    <p class="muted">أسماء شائعة: @@alias@@</p>
    <p>@@en@@</p>
  </div></section>

  <section class="s"><h2>مظهر الإصابة وعلامات الاستدلال</h2><div class="card">@@sym@@</div></section>
  <section class="s"><h2>إمتى تظهر وتوقيت المكافحة</h2><div class="card">@@tim@@</div></section>
  <section class="s"><h2>الوقاية في الحقل والمنشآت</h2><div class="card">@@cult@@</div></section>
  <section class="s"><h2>المكافحة الحيوية والأعداء الطبيعية</h2><div class="card">@@bio@@</div></section>

  <section class="s"><h2>الطعوم السامة المعتمدة</h2>
    <div class="tw"><table class="t"><thead><tr><th>المستحضر</th><th>المادة الفعالة</th><th>المعدل</th><th>التصنيف ورقم التسجيل</th></tr></thead><tbody>@@rows@@</tbody></table></div>
    <p class="muted" style="margin-top:8px">الجدول منقول من جدول الفئران في توصيات لجنة المبيدات (ص ٢٦٦) في نسخة البيانات المتاحة على الموقع. راجع جدول الفئران في نسختك من الكتاب وملصق العبوة قبل أي استخدام — المعدلات للفدان في الحقول والمزارع وحدائق الفاكهة.</p>
  </section>

  <section class="s"><h2>المواد الفعالة المستخدمة</h2><div class="card"><ul class="acts">@@acts@@</ul></div></section>

  <section class="s"><h2>طريقة العمل والسلامة</h2><div class="card">@@chem@@</div></section>

  <section class="s"><h2>المصادر</h2><div class="card"><ul class="acts">@@srcs@@</ul></div></section>

  <div class="nav-links"><a href="photos.html">المعرض</a><a href="library.html">المكتبة</a><a href="diseases-index.html">فهرس الأمراض</a><a href="products.html">دليل المستحضرات</a></div>
  <div class="sign"><div><b>م. كريم ربيع</b><span>مهندس مكافحة آفات — اجرو تيك جروب</span></div><div>القوارض</div></div>
  <p class="muted" style="margin-top:10px">كل الأرقام منقولة من بيانات الموقع (توصيات لجنة مبيدات الآفات الزراعية)؛ اللي مش موجود في البيانات مكتوب «—» ومش بنحسبه بالنيابة.</p>
</div>

<footer><div class="w"><a href="index.html">الرئيسية</a><a href="crops.html">المحاصيل</a><a href="sections.html">كل الأقسام</a> · <a href="videos.html">الفيديوهات</a> <a href="guide.html">دليل المبيدات</a></div></footer>
<script src="js/all-sections.js?v=573" defer></script>
<script src="js/pwa-install.js?v=573" defer></script>
</body>
</html>
'''

img = R.get('image') or ''
imgtag = ('<img src="%s" alt="القوارض">' % esc(img)) if img else ''
facts = ''.join('<div class="f"><b>%s</b><span>%s</span></div>' % (esc(v), esc(k)) for k, v in (
    ('النوع', R.get('type')), ('المحاصيل', 'حقلية وفاكهة ومخازن'), ('موسم الظهور', 'طوال العام'),
    ('مستحضرات معتمدة', str(len(R.get('products') or [])))))

chem = (R.get('control') or {}).get('chemical', '')
page = PAGE
for k, v in (('@@sci@@', esc(R.get('scientific'))), ('@@alias@@', esc('، '.join(R.get('aliases') or []))),
             ('@@en@@', esc(R.get('name_en'))), ('@@sym@@', paras(R.get('symptoms'))),
             ('@@tim@@', paras(R.get('timing'))), ('@@cult@@', paras((R.get('control') or {}).get('cultural'))),
             ('@@bio@@', paras((R.get('control') or {}).get('biological'))), ('@@chem@@', paras(chem)),
             ('@@img@@', imgtag), ('@@facts@@', facts), ('@@rows@@', prod_rows)):
    page = page.replace(k, v)
page = page.replace('@@acts@@', acts).replace('@@srcs@@', srcs)
io.open('rodents.html', 'w', encoding='utf-8').write(page)
print('rodents.html', len(page))
