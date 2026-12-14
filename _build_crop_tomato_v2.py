#!/usr/bin/env python3
"""يبني صفحة الطماطم بهوية خاصة (نموذج لكل محصول).
كل المحتوى من بيانات الموقع: data/crop-content.json (tomato) + data/library.json (الطماطم).
مفيش رقم أو توصية مكتوبة من عندنا."""
import json, io, os, re, html

CC = json.load(io.open('data/crop-content.json', encoding='utf-8'))['tomato']
ENTS = CC['entries']
LIB = [r for r in json.load(io.open('data/library.json', encoding='utf-8'))
       if isinstance(r, dict) and r.get('crop') == 'الطماطم']

def clean_img(p):
    return (p or '').split('?')[0]

def esc(t):
    return html.escape(str(t or ''))

def short(t, n):
    t = re.sub(r'\s+', ' ', str(t or '')).strip()
    return t if len(t) <= n else t[:n].rsplit(' ', 1)[0] + '…'

# ---------- تجميع البيانات ----------
kinds = {}
for e in ENTS:
    k = e.get('kind') or 'غير محدد'
    kinds[k] = kinds.get(k, 0) + 1

pests = []
for r in LIB:
    if r['pest'] not in pests:
        pests.append(r['pest'])
by_pest = {p: [r for r in LIB if r['pest'] == p] for p in pests}
phis = [r['phi'] for r in LIB if isinstance(r.get('phi'), int)]

# أعراض: ندّي الأولوية للي معاه صورة ووصف
sym = [e for e in ENTS if e.get('symptoms') and clean_img(e.get('img'))]
sym.sort(key=lambda e: (0 if os.path.exists(clean_img(e['img'])) else 1, -(len(e['symptoms']))))
SYM = sym[:18]

# أمراض رئيسية لدورة الإصابة: فيروسي/بكتيري/فطري مع نص توقيت
main = [e for e in ENTS if e.get('timing') and (e.get('kind') in ('فيروس', 'مرض بكتيري', 'مرض فطري'))]
MAIN = main[:3]

MISTAKES = [
    ("شتلة مجهولة المصدر", "لتوفير الفرق في السعر — بتيجي مع فيروس أو بكتيريا تخرب الموسم كله."),
    ("آزوت زيادة في أول الموسم", "ورق كبير، عقد قليل، وإصابة أعلى."),
    ("ري غزير بعد جفاف", "تشقق ثمار وعفن طرف زهري."),
    ("رش نفس المجموعة ٤–٥ مرات", "مقاومة سريعة وخسارة الفلوس."),
    ("الرش في عز الحر أو وقت التزهير", "حرق وتقليل عقد وضرر للنحل."),
]

CHECK = [
    ("هل التشخيص صح؟", "ابدأ من العَرَض والصورة قبل اسم المستحضر.", "diseases-index.html"),
    ("هل المستحضر مسجّل على الطماطم؟", "كل مستحضر في الدليل له محصوله ومعدله.", "products.html"),
    ("فترة الأمان كام يوم؟", "احسب آخر يوم رش قبل الحصاد.", "phi.html"),
    ("الخلط صح؟", "قواعد الخلط قبل ما تحط حاجة في التنك.", "mix.html"),
]

stat_diseases = sum(v for k, v in kinds.items() if k in ('فيروس', 'مرض بكتيري', 'مرض فطري', 'نيماتودا', 'فيتوبلازما'))
stat_pests = sum(v for k, v in kinds.items() if k in ('حشرة', 'أكاروس'))

# ---------- بناء الأقسام ----------
sym_cards = []
for e in SYM:
    img = clean_img(e.get('img'))
    has_img = bool(img) and os.path.exists(img)
    link = 'disease-tomato-%s.html' % e['id'].replace('_', '-')
    if not os.path.exists(link):
        link = 'crop.html?c=tomato&d=%s' % e['id']
    sym_cards.append(
        '<a class="t-card" href="%s">%s<div class="t-cbody"><span class="t-kind">%s</span>'
        '<b>%s</b><p>%s</p></div></a>' % (
            link,
            ('<img src="%s" alt="%s" loading="lazy" decoding="async">' % (esc(img), esc(e['name_ar']))) if has_img else '<div class="t-noimg">%s</div>' % esc(e['name_ar']),
            esc(e.get('kind') or 'عَرَض'), esc(e['name_ar']), esc(short(e['symptoms'], 110))))

cycle_cards = []
for e in MAIN:
    c = e.get('control') or {}
    cult = c.get('cultural') if isinstance(c, dict) else ''
    cycle_cards.append(
        '<article class="t-cycle"><b>%s</b><ol>'
        '<li><span>إمتى بيظهر</span><p>%s</p></li>'
        '<li><span>الأعراض اللي تشوفها</span><p>%s</p></li>'
        '<li><span>الوقائي في البيانات</span><p>%s</p></li>'
        '</ol></article>' % (esc(e['name_ar']), esc(short(e.get('timing'), 190)),
                             esc(short(e.get('symptoms'), 190)), esc(short(cult, 190))))

prog = []
for p in pests:
    rows = by_pest[p]
    trs = ''.join('<tr><td data-l="المستحضر"><b>%s</b></td><td data-l="المادة الفعالة">%s</td>'
                  '<td data-l="المعدل">%s</td><td data-l="فترة الأمان">%s</td><td data-l="صفحة">%s</td></tr>' % (
                      esc(r.get('trade')), esc(r.get('active')), esc(r.get('rate')),
                      esc(r.get('phi') if r.get('phi') is not None else '—'), esc(r.get('book_page'))) for r in rows[:14])
    more = ''
    if len(rows) > 14:
        more = '<p class="t-more">و%s مستحضر تاني على نفس الآفة في <a href="products.html">دليل المستحضرات</a>.</p>' % (len(rows) - 14)
    prog.append('<details class="t-pest"><summary><span>%s</span><i>%d مستحضر</i></summary>'
                '<div class="t-tablewrap"><table class="t-table"><thead><tr><th>المستحضر</th><th>المادة الفعالة</th><th>المعدل</th><th>فترة الأمان</th><th>صفحة</th></tr></thead><tbody>%s</tbody></table></div>%s</details>' % (
                    esc(p), len(rows), trs, more))

mistakes = ''.join('<li><b>%s</b><span>%s</span></li>' % (esc(a), esc(b)) for a, b in MISTAKES)
checks = ''.join('<a class="t-check" href="%s"><b>%s</b><span>%s</span></a>' % (esc(u), esc(q), esc(d)) for q, d, u in CHECK)

page = '''<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<script>if("serviceWorker" in navigator){window.addEventListener("load",function(){navigator.serviceWorker.register("sw.js?v=572").catch(function(){})})}</script>
<script src="js/pageface.js?v=567"></script>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>الطماطم — اعرف المرض، برنامج الرش، والأخطاء اللي بتكلف الموسم | اجرو تيك جروب</title>
<meta name="description" content="صفحة الطماطم: @@n_ent@@ مدخل مرضي وحشري من بيانات الموقع بصور الأعراض، دورة الإصابة، برنامج الرش بـ@@n_lib@@ مستحضر مسجّل بالمعدل وفترة الأمان ورقم صفحة التوصيات — م. كريم ربيع.">
<link rel="canonical" href="https://karim-rabie-4172.github.io/agrotech-diagnose/crop-tomato.html">
<meta name="theme-color" content="#7a1f12">
<meta property="og:type" content="article">
<meta property="og:site_name" content="اجرو تيك جروب">
<meta property="og:title" content="الطماطم — اعرف المرض، برنامج الرش، والأخطاء اللي بتكلف الموسم">
<meta property="og:description" content="@@n_ent@@ مدخل مرضي وحشري بصور الأعراض، دورة الإصابة، و@@n_lib@@ مستحضر مسجّل على الطماطم بالمعدل وفترة الأمان.">
<meta property="og:url" content="https://karim-rabie-4172.github.io/agrotech-diagnose/crop-tomato.html">
<meta property="og:image" content="https://karim-rabie-4172.github.io/agrotech-diagnose/images/heroes/tomato.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/agrotech-diagnose/favicon-2026.ico?v=570" sizes="any">
<link rel="stylesheet" href="fonts/cairo.css?v=567">
<script type="application/ld+json">{"@context":"https://schema.org","@type":"Article","headline":"الطماطم — الأمراض وبرنامج الرش","inLanguage":"ar","url":"https://karim-rabie-4172.github.io/agrotech-diagnose/crop-tomato.html","author":{"@type":"Person","name":"م. كريم ربيع","jobTitle":"مهندس مكافحة آفات"},"publisher":{"@type":"Organization","name":"اجرو تيك جروب"},"about":{"@type":"Thing","name":"الطماطم"}}</script>
<style>
:root{--t-red:#c0392b;--t-dark:#5e1a12;--t-cream:#fbf3ea;--t-paper:#fffaf4;--t-green:#1f4d2e;--t-gold:#d9a441;--t-ink:#2a1d18;--t-muted:#7b6a62;--t-line:rgba(94,26,18,.14)}
*{box-sizing:border-box}
body{margin:0;background:var(--t-cream);color:var(--t-ink);font-family:'Cairo',system-ui,Tahoma,sans-serif;font-weight:600;line-height:1.85;font-size:17px}
img{max-width:100%;display:block}
a{color:var(--t-green)}
.w{max-width:980px;margin:0 auto;padding:0 16px}
/* هيدر مختلف */
.t-head{position:absolute;top:0;left:0;right:0;z-index:40;background:linear-gradient(180deg,rgba(0,0,0,.42),rgba(0,0,0,0));color:#fff;padding:10px 0}
.t-head .w{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
.t-brand{display:flex;align-items:center;gap:9px;color:#f8efe6;text-decoration:none;font-weight:900}
.t-brand img{width:38px;height:38px;border-radius:10px;background:#fff;padding:2px}
.t-brand b{font-size:15px;text-shadow:0 1px 6px rgba(0,0,0,.45)}
.t-nav a{color:#ffe6d6;text-shadow:0 1px 6px rgba(0,0,0,.45);text-decoration:none;font-size:13.5px;font-weight:800;margin-inline-start:12px}
@media(max-width:620px){.t-nav a{font-size:12.5px;margin-inline-start:9px}.t-head{position:static;background:#0b2e22;padding:10px 0 12px;box-shadow:0 2px 10px rgba(0,0,0,.22)}.t-hero{padding-top:10px!important}.t-hero .scrim{display:none}.t-hero .w{padding-bottom:16px!important}section{padding-top:14px!important;padding-bottom:14px!important}.t-sign{margin-top:12px;margin-bottom:8px}footer{padding:14px 0 26px}}
/* هيرو */
.t-hero{position:relative;background:#5e1a12 url('images/heroes/tomato.jpg') 68% 42%/cover no-repeat;color:#fff6ee;padding:92px 0 0;overflow:hidden}
.t-hero:before{content:"";position:absolute;inset:0;background:linear-gradient(115deg,rgba(192,57,43,.52) 0%,rgba(192,57,43,.47) 45%,rgba(192,57,43,.42) 100%)}
.t-hero .scrim{position:absolute;top:0;left:0;right:0;height:170px;background:linear-gradient(180deg,rgba(0,0,0,.78) 0%,rgba(0,0,0,.45) 55%,rgba(0,0,0,0) 100%);z-index:1}
.bc-bar{display:none!important}

.t-hero .w{position:relative;z-index:2;padding-bottom:46px}
.t-kicker{display:inline-block;background:rgba(255,255,255,.14);border:1px solid rgba(255,255,255,.25);border-radius:999px;padding:4px 14px;font-size:12.5px;font-weight:900;letter-spacing:.3px}
.t-hero h1{text-shadow:0 3px 18px rgba(0,0,0,.45);font-size:clamp(38px,9vw,64px);font-weight:900;line-height:1.05;margin:14px 0 8px;letter-spacing:-1px}
.t-hero p{text-shadow:0 1px 10px rgba(0,0,0,.4);font-size:16px;font-weight:700;color:#ffe3d5;max-width:640px;margin:0 0 18px}
.t-menu-wrap{background:var(--t-cream);padding:14px 0 2px}
.t-menu{background:var(--t-paper);border:1.5px solid var(--t-line);border-radius:20px;padding:13px;box-shadow:0 8px 22px rgba(94,26,18,.08)}
.t-menu-head{display:flex;align-items:baseline;gap:8px;margin:0 3px 10px;flex-wrap:wrap}
.t-menu-head b{font-size:14.5px;color:var(--t-dark);font-weight:900}
.t-menu-head span{font-size:12px;color:var(--t-muted);font-weight:700}
.t-menu-grid{display:grid;grid-template-columns:1fr 1fr;gap:8px}
@media(min-width:760px){.t-menu-grid{grid-template-columns:repeat(5,1fr)}}
.t-menu-grid a{display:flex;align-items:center;justify-content:center;text-align:center;min-height:46px;padding:8px 6px;border-radius:13px;background:#fff;border:1.5px solid var(--t-line);color:var(--t-dark);font-size:13px;font-weight:800;text-decoration:none;line-height:1.35}
.t-menu-grid a:first-child{background:var(--t-dark);border-color:var(--t-dark);color:#fff5ee}
.t-menu-grid a:active{transform:scale(.985)}
.t-stats{display:flex;gap:10px;flex-wrap:wrap}
.t-stat{background:rgba(0,0,0,.34);border:1px solid rgba(255,255,255,.22);border-radius:14px;padding:9px 14px;min-width:120px;backdrop-filter:blur(2px)}
.t-stat b{display:block;font-size:24px;font-weight:900;color:#ffd9a8;line-height:1.2}
.t-stat span{font-size:11.5px;font-weight:800;color:#f3cfc0}
/* شريط تنقل داخلي */
.t-sub{position:sticky;top:0;z-index:30;background:rgba(251,243,234,.96);backdrop-filter:blur(6px);border-bottom:1px solid var(--t-line)}
.t-sub .w{display:flex;gap:6px;overflow-x:auto;padding:9px 16px;scrollbar-width:none}
.t-sub a{flex:0 0 auto;text-decoration:none;font-size:13px;font-weight:900;color:var(--t-dark);background:#fff;border:1px solid var(--t-line);border-radius:999px;padding:7px 13px}
.t-sub a:hover{background:#fdece2}
/* أقسام مرقّمة */
.t-sec{padding:30px 0 6px}
.t-sec > .w > h2{display:flex;align-items:center;gap:10px;font-size:clamp(21px,4.6vw,27px);font-weight:900;color:var(--t-dark);margin:0 0 6px;line-height:1.35}
.t-sec h2 .num{flex:0 0 auto;width:34px;height:34px;border-radius:11px;background:var(--t-red);color:#fff;display:inline-flex;align-items:center;justify-content:center;font-size:16px;font-weight:900}
.t-sec .lead{font-size:14.5px;font-weight:700;color:var(--t-muted);margin:0 0 14px}
/* كروت الأعراض */
.t-scroll{display:grid;grid-auto-flow:row;grid-template-columns:1fr;gap:12px;overflow:visible;padding:2px 2px 12px}
@media(min-width:760px){.t-scroll{grid-auto-flow:row;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));grid-auto-columns:auto;overflow:visible}}
.t-card{scroll-snap-align:start;display:flex;flex-direction:column;min-width:0;text-decoration:none;color:inherit;background:var(--t-paper);border:1.5px solid var(--t-line);border-radius:18px;overflow:hidden;box-shadow:0 6px 18px rgba(94,26,18,.06)}
.t-card img{width:100%;height:172px;object-fit:cover;object-position:center;background:#efe2d6;display:block}
.t-noimg{height:172px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px;background:linear-gradient(135deg,#f6e9de,#efe2d6);color:var(--t-dark);font-weight:900;font-size:14px;text-align:center;padding:12px;border-bottom:1.5px solid var(--t-line)}
.t-noimg i{font-style:normal;font-size:11.5px;font-weight:800;color:var(--t-muted);background:#fff;border:1px solid var(--t-line);border-radius:999px;padding:2px 9px}
.t-cbody{padding:11px 13px 14px;display:flex;flex-direction:column;min-width:0;flex:1 1 auto}
.t-cbody b,.t-cbody p,.t-kind{overflow-wrap:anywhere;word-break:break-word;hyphens:auto;max-width:100%}
.t-kind{display:inline-block;background:#fde6db;color:#a5341f;border-radius:999px;padding:1px 9px;font-size:11.5px;font-weight:900;margin-bottom:6px}
.t-cbody b{display:block;font-size:15.5px;font-weight:900;color:var(--t-dark);line-height:1.5}
.t-cbody p{margin:5px 0 0;font-size:13px;font-weight:700;color:#5c4a42;line-height:1.75}
/* دورة الإصابة */
.t-cycle{background:var(--t-paper);border:1.5px solid var(--t-line);border-radius:18px;padding:16px 18px;margin-bottom:12px}
.t-cycle > b{display:block;font-size:18px;font-weight:900;color:var(--t-dark);margin-bottom:8px}
.t-cycle ol{margin:0;padding:0;list-style:none;counter-reset:c}
.t-cycle li{counter-increment:c;position:relative;padding-inline-start:34px;margin-bottom:10px}
.t-cycle li:before{content:counter(c);position:absolute;inset-inline-start:0;top:2px;width:24px;height:24px;border-radius:50%;background:var(--t-green);color:#fff;font-size:12px;font-weight:900;display:flex;align-items:center;justify-content:center}
.t-cycle li span{display:block;font-size:12.5px;font-weight:900;color:var(--t-red)}
.t-cycle li p{margin:2px 0 0;font-size:14px;font-weight:700;color:#4d3d36;line-height:1.8}
/* برنامج الرش */
.t-pest{background:var(--t-paper);border:1.5px solid var(--t-line);border-radius:14px;margin-bottom:9px;overflow:hidden}
.t-pest summary{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:13px 15px;cursor:pointer;font-weight:900;color:var(--t-dark);font-size:15.5px;list-style:none}
.t-pest summary::-webkit-details-marker{display:none}
.t-pest summary i{font-style:normal;font-size:11.5px;font-weight:900;color:#a5341f;background:#fde6db;border-radius:999px;padding:2px 9px}
.t-pest[open] summary{background:#fdf1e8;border-bottom:1px solid var(--t-line)}
.t-tablewrap{overflow-x:auto}
.t-table{width:100%;border-collapse:collapse;font-size:12.5px;font-weight:700;min-width:560px}
.t-table th{background:#f7e9df;color:var(--t-dark);font-weight:900;font-size:11.5px;padding:8px 9px;text-align:right;white-space:nowrap}
.t-table td{padding:8px 9px;border-top:1px solid rgba(94,26,18,.08);color:#4d3d36;vertical-align:top}
.t-table td b{color:var(--t-dark)}
.t-more{margin:0;padding:9px 14px;font-size:12px;font-weight:800;color:var(--t-muted);background:#fdf6ef}
/* أخطاء */
.t-mistakes{list-style:none;margin:0;padding:0;display:grid;gap:10px}
.t-mistakes li{background:var(--t-paper);border:1.5px solid var(--t-line);border-inline-start:5px solid var(--t-red);border-radius:12px;padding:12px 15px}
.t-mistakes b{display:block;font-size:15.5px;font-weight:900;color:var(--t-dark)}
.t-mistakes span{display:block;font-size:13.5px;font-weight:700;color:#5c4a42;margin-top:3px}
/* قبل الرش */
.t-checks{display:grid;gap:10px;grid-template-columns:repeat(auto-fill,minmax(210px,1fr))}
.t-check{display:block;text-decoration:none;color:inherit;background:var(--t-green);border-radius:14px;padding:14px 16px}
.t-check b{display:block;font-size:15px;font-weight:900;color:#eaf3ec}
.t-check span{display:block;font-size:12.5px;font-weight:700;color:#bcd3c2;margin-top:4px}
/* توقيع */
.t-sign{margin:26px 0 10px;padding:20px;border-radius:18px;background:linear-gradient(135deg,#5e1a12,#c0392b);color:#fff3ea;display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap}
.t-sign b{display:block;font-size:21px;font-weight:900}
.t-sign span{font-size:13px;font-weight:700;color:#ffd9c6}
.t-sign .mark{font-size:26px;font-weight:900;color:#ffd9a8}
.t-src{margin:16px 0 0;font-size:12px;font-weight:700;color:var(--t-muted);line-height:1.9;background:var(--t-paper);border:1.5px solid var(--t-line);border-radius:12px;padding:12px 14px}
.t-pdfs-h{font-size:16px;font-weight:900;color:var(--t-dark);margin:18px 0 8px}
.t-pdfs{display:flex;flex-wrap:wrap;gap:8px}
.t-pdfs a{text-decoration:none;font-size:13px;font-weight:900;color:var(--t-dark);background:#fff;border:1.5px solid var(--t-line);border-radius:999px;padding:8px 15px}
.t-pdfs a:hover{background:#fdece2}
footer{padding:20px 0 36px;font-size:12.5px;font-weight:700;color:var(--t-muted);text-align:center}
footer a{margin:0 6px}
</style>
</head>
<body>

<header class="t-head"><div class="w">
  <a class="t-brand" href="index.html"><img src="images/brand/logo-2026-group.jpg" alt="اجرو تيك جروب" width="38" height="38"><b>اجرو تيك جروب</b></a>
  <nav class="t-nav"><a href="crops.html">كل المحاصيل</a><a href="products.html">دليل المستحضرات</a><a href="index.html">الرئيسية</a><a href="videos.html">الفيديوهات</a> <a href="guide.html">دليل المبيدات</a> <a href="deficiency.html?v=567" style="color:#facc15">نقص العناصر</a> <a href="images.html?v=568">مكتبة الصور</a> <a href="diseases.html">أمراض من المراجع</a></nav>
</div></header>

<div class="t-hero"><div class="scrim"></div><div class="w">
  <h1>الطماطم</h1>
  <p>من العَرَض اللي على الورقة لحد آخر رشة: اعرف المشكلة، شوف إمتى بتحصل، واقرا المستحضر المسجّل بمعدله وفترة أمانه ورقم صفحة التوصية.</p>
  <div class="t-stats">
    <div class="t-stat"><b>@@stat_d@@</b><span>مرض مسجّل</span></div>
    <div class="t-stat"><b>@@stat_p@@</b><span>آفة حشرية وأكاروسية</span></div>
    <div class="t-stat"><b>@@n_lib@@</b><span>مستحضر مسجّل على الطماطم</span></div>
    <div class="t-stat"><b>@@phi_min@@–@@phi_max@@</b><span>فترة أمان (يوم)</span></div>
  </div>
</div></div>

<div class="t-menu-wrap"><div class="w">
  <div class="t-menu">
    <div class="t-menu-head"><b>ملف المحصول</b><span>محدَّث من بيانات الموقع</span></div>
    <div class="t-menu-grid">
      <a href="#symptoms">١ · الأعراض</a>
      <a href="#cycle">٢ · دورة الإصابة</a>
      <a href="#program">٣ · برنامج الرش</a>
      <a href="#mistakes">٤ · أخطاء متكررة</a>
      <a href="#check">٥ · قبل ما ترش</a>
    </div>
  </div>
</div></div>

<section class="t-sec" id="symptoms"><a id="diseases"></a><div class="w">
  <h2><span class="num">١</span> اعرف المشكلة من العَرَض</h2>
  <p class="lead">صور وأعراض من صفحات الأمراض نفسها. دوس على الكارت تفتح الصفحة الكاملة بالمستحضرات.</p>
  <div class="t-scroll">@@sym_cards@@</div>
</div></section>

<section class="t-sec" id="cycle"><div class="w">
  <h2><span class="num">٢</span> دورة الإصابة — من نص البيانات</h2>
  <p class="lead">تلات خطوات لكل مرض: إمتى بيظهر، الأعراض، والوقائي المكتوب في البيانات. مفيش جملة مضافة من عندنا.</p>
  @@cycle_cards@@
</div></section>

<section class="t-sec" id="program"><a id="spray"></a><div class="w">
  <h2><span class="num">٣</span> برنامج الرش — @@n_lib@@ مستحضر مسجّل</h2>
  <p class="lead">مجمّع بالآفة. كل سطر منقول من توصيات لجنة المبيدات كما هي في المكتبة، ورقم الصفحة جنبه. راجع ملصق العبوة قبل الاستخدام.</p>
  @@prog@@
</div></section>

<section class="t-sec" id="mistakes"><div class="w">
  <h2><span class="num">٤</span> أخطاء بتتكرر وبتكلف الموسم</h2>
  <p class="lead">من دليل المحصول على الموقع.</p>
  <ul class="t-mistakes">@@mistakes@@</ul>
</div></section>

<section class="t-sec" id="check"><div class="w">
  <h2><span class="num">٥</span> قبل ما ترش — أربع أسئلة</h2>
  <p class="lead">الترتيب ده بيوفر فلوس ورشات.</p>
  <div class="t-checks">@@checks@@</div>

  <h3 class="t-pdfs-h">أدلة الطماطم PDF</h3>
  <div class="t-pdfs">@@pdfs@@</div>

  <div class="t-sign"><div><b>م. كريم ربيع</b><span>مهندس مكافحة آفات — اجرو تيك جروب</span></div><div class="mark">طماطم</div></div>
  <p class="t-src">
    المصادر: توصيات لجنة مبيدات الآفات الزراعية — وزارة الزراعة واستصلاح الأراضي، إصدار ٢٠٢٥ (صفحات @@pages@@ في بيانات الموقع)، وبيانات صفحات الأمراض في الموقع.
    الأرقام والمعدلات منقولة كما هي؛ اللي مش موجود في البيانات مكتوب «—» ومش بنحسبه بالنيابة.
  </p>
</div></section>

<footer><div class="w">
  <a href="index.html">الرئيسية</a> · <a href="crops.html">فهرس المحاصيل</a> · <a href="products.html">دليل المستحضرات</a> · <a href="phi.html">فترة الأمان</a> · <a href="sitemap.html">خريطة الموقع</a> · <a href="videos.html">الفيديوهات</a> · <a href="guide.html">دليل المبيدات</a> · <a href="deficiency.html?v=567" style="color:#facc15">نقص العناصر</a> · <a href="images.html?v=568">مكتبة الصور</a> <a href="diseases.html">أمراض من المراجع</a>
</div></footer>

<script src="js/pwa-install.js?v=567" defer></script>
<script src="js/share.js?v=567" defer></script>
<script src="js/splash.js?v=567" defer></script>
<script src="js/visits.js?v=567" defer></script>
<script src="js/bidi.js?v=567" defer></script>
<script src="js/actives-ar.js?v=567" defer></script>
<script src="js/crop-chips.js?v=572"></script>
<script src="js/wx-chip.js?v=567" defer></script>
<script src="js/img-zoom.js?v=1" defer></script>
</body>
</html>
'''
PDFS = [('pdf/tomato-guide-6.pdf', 'دليل زراعة الطماطم وإنتاجها'), ('pdf/tomato-10.pdf', 'أمراض الطماطم'),
        ('pdf/pest-tomato-23.pdf', 'آفات الطماطم وبرنامج المكافحة'), ('pdf/spray-card-tomato.pdf', 'كارت الرش'),
        ('pdf/card2026-tomato.pdf', 'بطاقة الموسم ٢٠٢٦'), ('pdf/wd-tomato-6.pdf', 'حشائش الطماطم')]
pdfs_html = ''.join('<a href="%s" target="_blank" rel="noopener">%s</a>' % (u, t) for u, t in PDFS if os.path.exists(u))
VALS = dict(pdfs=pdfs_html, n_ent=len(ENTS), n_lib=len(LIB), stat_d=stat_diseases, stat_p=stat_pests,
            phi_min=min(phis) if phis else '—', phi_max=max(phis) if phis else '—',
            sym_cards=''.join(sym_cards), cycle_cards=''.join(cycle_cards), prog=''.join(prog),
            mistakes=mistakes, checks=checks,
            pages='، '.join(str(p) for p in sorted({r.get('book_page') for r in LIB if r.get('book_page')})))
for k, v in VALS.items():
    page = page.replace('@@%s@@' % k, str(v))

io.open('crop-tomato.html', 'w', encoding='utf-8').write(page)
print('written', len(page), 'bytes; entries', len(ENTS), 'lib rows', len(LIB))
