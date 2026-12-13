# -*- coding: utf-8 -*-
"""يبني صفحات قسم «أمراض المحاصيل من المراجع» من data/dz.json"""
import json, os, io, html, math

OUT = '/downloads/dz'
data = json.load(open(OUT + '/data/dz.json', encoding='utf-8'))
cards = data['cards']

# تجميع: نفس المرض + نفس الكتاب = كارت واحد، والصفحة الأولى أساسية
groups = {}
order = []
for c in cards:
    k = (c['ar'], c['book'])
    if k not in groups:
        groups[k] = {'main': c, 'extra': []}
        order.append(k)
    else:
        groups[k]['extra'].append(c)
items = [groups[k] for k in order]
items.sort(key=lambda g: (g['main']['crop'], g['main']['ar']))

PER_PAGE = 90
pages = [items[i:i + PER_PAGE] for i in range(0, len(items), PER_PAGE)]
print('cards', len(cards), 'groups', len(items), 'pages', len(pages))

crops = sorted({g['main']['crop'] for g in items})
kinds = sorted({g['main']['kind'] for g in items})

CSS = """
:root{--green-900:#0b2e22;--green-700:#155f45;--gold:#c8a24a;--cream:#f7f4ec;--ink:#14251e;--muted:#5c6f66}
*{box-sizing:border-box}
body{margin:0;background:var(--cream);color:var(--ink);font-family:"Cairo",system-ui,Tahoma,sans-serif;line-height:1.7}
.wrap{width:min(1180px,94vw);margin-inline:auto}
header{background:var(--green-900);color:#f7f4ec;padding:14px 0}
header .wrap{display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap}
header a{color:#f7f4ec;text-decoration:none;font-weight:700;font-size:14px}
header b{font-size:19px}
.hero{background:linear-gradient(160deg,#10402f,#0b2e22);color:#f7f4ec;padding:26px 0 30px}
.hero h1{margin:0 0 6px;font-size:26px}
.hero p{margin:0;color:#cfd8cf;font-size:14px;max-width:70ch}
.filters{display:flex;gap:10px;flex-wrap:wrap;margin:18px 0 8px}
.filters select,.filters input{font-family:inherit;font-size:14px;padding:9px 12px;border-radius:12px;border:1px solid #ddd3bd;background:#fffdf7;color:var(--ink)}
.filters input{flex:1;min-width:180px}
.count{font-size:13px;color:var(--muted);margin-bottom:14px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:16px;padding-bottom:40px}
.card{background:#fffdf7;border:1px solid #e6dcc4;border-radius:16px;overflow:hidden;display:flex;flex-direction:column}
.card img{width:100%;height:210px;object-fit:contain;display:block;background:#fff;cursor:zoom-in}
.card .b{padding:10px 12px 12px}
.card h3{margin:0;font-size:15px;color:var(--green-900)}
.card .en{margin:2px 0 0;font-size:12px;color:var(--green-700);font-style:italic}
.card .meta{margin:6px 0 0;font-size:12px;color:var(--muted)}
.card .src{margin:6px 0 0;font-size:11.5px;color:#8a7a4a}
.card .extra{display:flex;gap:6px;margin-top:8px;flex-wrap:wrap}
.card .extra img{width:52px;height:52px;object-fit:cover;border-radius:8px;border:1px solid #e6dcc4}
.tag{display:inline-block;background:#eef3ee;color:var(--green-700);border-radius:9px;padding:1px 8px;font-size:11px;font-weight:700;margin-inline-start:6px}
.pager{display:flex;gap:8px;justify-content:center;padding:0 0 34px}
.pager a{background:#fffdf7;border:1px solid #ddd3bd;border-radius:10px;padding:8px 14px;text-decoration:none;color:var(--green-900);font-weight:700;font-size:14px}
.pager a.on{background:var(--green-900);color:#f7f4ec}
#lb{position:fixed;inset:0;background:rgba(6,20,15,.93);display:none;align-items:center;justify-content:center;flex-direction:column;z-index:99;padding:18px}
#lb img{max-width:96vw;max-height:82vh;border-radius:10px}
#lb .cap{color:#f7f4ec;font-size:13px;margin-top:10px;text-align:center}
footer{background:#0b2e22;color:#cfd8cf;font-size:12.5px;padding:18px 0;text-align:center}
"""

JS = """
const st={crop:'',kind:'',q:''};
function apply(){
 const cards=[...document.querySelectorAll('.card')];
 let n=0;
 cards.forEach(c=>{
  const okC=!st.crop||c.dataset.crop===st.crop;
  const okK=!st.kind||c.dataset.kind===st.kind;
  const okQ=!st.q||c.dataset.name.includes(st.q);
  const show=okC&&okK&&okQ;
  c.style.display=show?'':'none';
  if(show)n++;
 });
 document.getElementById('cnt').textContent=n+' نتيجة في الصفحة دي';
}
document.getElementById('fc').onchange=e=>{st.crop=e.target.value;apply()};
document.getElementById('fk').onchange=e=>{st.kind=e.target.value;apply()};
document.getElementById('fq').oninput=e=>{st.q=e.target.value.trim();apply()};
function openLb(src,cap){const lb=document.getElementById('lb');lb.querySelector('img').src=src;lb.querySelector('.cap').textContent=cap;lb.style.display='flex'}
document.getElementById('lb').onclick=()=>document.getElementById('lb').style.display='none';
apply();
"""

def card_html(g, idx):
    m = g['main']
    cap = '%s — %s · %s · ص %d' % (m['ar'], m['crop'], m['book'], m['page'])
    extra = ''.join('<img loading="lazy" src="%s" alt="%s" onclick="openLb(\'%s\',\'%s ص %d\')">' % (
        e['img'], html.escape(e['ar']), e['img'], html.escape(e['ar']), e['page']) for e in g['extra'][:6])
    en = '<p class="en">%s</p>' % html.escape(m['en']) if m['en'] else ''
    return """<article class="card" data-crop="%s" data-kind="%s" data-name="%s">
<img loading="lazy" src="%s" alt="%s" onclick="openLb('%s','%s')">
<div class="b"><h3>%s<span class="tag">%s</span></h3>%s
<p class="meta">%s</p>
<p class="src">المصدر: %s · ص %d</p>%s</div></article>""" % (
        html.escape(m['crop']), html.escape(m['kind']), html.escape(m['ar'] + ' ' + m['en']),
        m['img'], html.escape(m['ar']), m['img'], html.escape(cap),
        html.escape(m['ar']), html.escape(m['kind']), en,
        html.escape(m['crop']), html.escape(m['book']), m['page'],
        ('<div class="extra">%s</div>' % extra) if extra else '')

def page_html(pi, chunk):
    opts_c = ''.join('<option value="%s">%s</option>' % (html.escape(c), html.escape(c)) for c in crops)
    opts_k = ''.join('<option value="%s">%s</option>' % (html.escape(k), html.escape(k)) for k in kinds)
    pager = ''.join('<a class="%s" href="diseases%s.html">%d</a>' % ('on' if i == pi else '', '' if i == 0 else '-%d' % (i + 1), i + 1) for i in range(len(pages)))
    body = ''.join(card_html(g, i) for i, g in enumerate(chunk))
    return """<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>أمراض المحاصيل من المراجع — اجرو تيك</title>
<meta name="description" content="لوحات أمراض المحاصيل مقصوصة من كتب المراجع، مع المصدر ورقم الصفحة لكل صورة. إعداد م. كريم ربيع — اجرو تيك.">
<link rel="stylesheet" href="fonts/cairo.css"><link rel="stylesheet" href="dz.css">
</head><body>
<header><div class="wrap"><a href="index.html"><b>اجرو تيك</b> جروب</a>
<nav><a href="index.html">الرئيسية</a> <a href="gallery.html">مكتبة الصور</a> <a href="deficiency.html">نقص العناصر</a> <a href="diseases.html">أمراض من المراجع</a></nav></div></header>
<div class="hero"><div class="wrap"><h1>أمراض المحاصيل من المراجع</h1>
<p>لوحات الأمراض زي ما هي مقصوصة من كتب المراجع العالمية (CIMMYT، ICAR، SDSU، OMAF، NMSU، Purdue، CABI)، وكل صورة تحت مصدرها ورقم صفحتها. اضغط أي صورة للتكبير.</p></div></div>
<div class="wrap">
<div class="filters"><select id="fc"><option value="">كل المحاصيل</option>%s</select>
<select id="fk"><option value="">كل الأنواع</option>%s</select>
<input id="fq" placeholder="ابحث باسم المرض…"></div>
<div class="count" id="cnt"></div>
<div class="grid">%s</div>
<div class="pager">%s</div>
</div>
<div id="lb"><img src="" alt=""><div class="cap"></div></div>
<footer>إعداد وتجميع: م. كريم ربيع — مهندس مكافحة آفات · اجرو تيك جروب · الصور من الكتب المذكورة تحت كل لوحة، والحقوق لأصحابها.</footer>
<script src="dz.js"></script></body></html>""" % (opts_c, opts_k, body, pager)

for pi, chunk in enumerate(pages):
    fn = 'diseases.html' if pi == 0 else 'diseases-%d.html' % (pi + 1)
    io.open(OUT + '/' + fn, 'w', encoding='utf-8').write(page_html(pi, chunk))
io.open(OUT + '/dz.css', 'w', encoding='utf-8').write(CSS)
io.open(OUT + '/dz.js', 'w', encoding='utf-8').write(JS)
print('pages written:', ['diseases.html'] + ['diseases-%d.html' % (i + 1) for i in range(1, len(pages))])
