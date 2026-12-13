#!/usr/bin/env python3
"""صفحات الأمراض المرقّمة: قالب مختلف لكل نوع (فطري / بكتيري / فيروسي / حشري) بمحتوى من بيانات الموقع."""
import io, os, re, json, html

CONTENT = json.load(io.open('data/crop-content.json', encoding='utf-8'))
LIB = json.load(io.open('data/library.json', encoding='utf-8'))
CROPS = json.load(io.open('data/crops.json', encoding='utf-8'))
CROP_AR = {c['key']: c['name'] for c in CROPS}

PAGES = [('eggplant', 1, 10), ('lettuce', 1, 10), ('cucumber', 1, 10), ('zucchini', 1, 10)]
try:
    MAP = json.load(io.open('data/disease-page-map.json', encoding='utf-8'))
except Exception:
    MAP = {}

KIND = {
    'فطري': dict(accent='#2f6d3a', label='مرض فطري', icon='🍄',
                 s2='إمتى بتظهر الإصابة', s3='الوقاية من البيانات', s4='المكافحة الحيوية',
                 lead='مرض فطري: الأعراض، ظروف الإصابة، والوقاية اللي مكتوبة في بيانات المحصول.'),
    'بكتيري': dict(accent='#8d6e63', label='مرض بكتيري', icon='🧫',
                   s2='إمتى بتظهر الإصابة', s3='الوقاية من البيانات', s4='المكافحة الحيوية',
                   lead='مرض بكتيري: الأعراض، ظروف الإصابة، والوقاية من بيانات المحصول.'),
    'فيروسي': dict(accent='#b03a2e', label='مرض فيروسي', icon='🦠',
                   s2='إمتى بتظهر الإصابة', s3='الوقاية ومكافحة الناقل', s4='ملاحظات إضافية',
                   lead='مرض فيروسي: الأعراض، طريقة الانتقال، ومكافحة الناقل من بيانات المحصول.'),
    'حشري': dict(accent='#d2691e', label='آفة حشرية', icon='🐛',
                 s2='إمتى بتظهر الإصابة', s3='الوقاية من البيانات', s4='المكافحة الحيوية',
                 lead='آفة حشرية: الضرر، مواعيد الظهور، والمستحضرات المسجّلة على المحصول.'),
}


def esc(t):
    return html.escape(str(t or ''))


def paras(t):
    t = (t or '').strip()
    if not t:
        return '<p class="muted">غير مذكور في بيانات الموقع.</p>'
    return ''.join('<p>%s</p>' % esc(x.strip()) for x in re.split(r'\n+', t) if x.strip())


def norm(s):
    s = re.sub(r'[إأآ]', 'ا', s or '')
    s = s.replace('ة', 'ه').replace('ى', 'ي').replace('ـ', '')
    s = re.sub(r'[^\w\s]', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()


def kind_of(name, entry):
    k = (entry or {}).get('kind') or ''
    if k == 'فيروس' or 'فيروس' in name:
        return 'فيروسي'
    if k == 'بكتيريا' or 'بكتير' in name:
        return 'بكتيري'
    if k in ('حشرة', 'أكاروس') or 'حشرة' in name:
        return 'حشري'
    return 'فطري'


def find_entry(crop, name):
    ents = [e for e in (CONTENT.get(crop, {}) or {}).get('entries') or [] if isinstance(e, dict)]
    n = norm(name)
    best, score = None, 0
    for e in ents:
        en = norm(e.get('name_ar') or '')
        if not en:
            continue
        if en == n:
            return e
        common = len(set(en.split()) & set(n.split()))
        if common > score:
            best, score = e, common
    return best if score >= 1 else None


def build(crop, n):
    f = 'disease-%s-%d.html' % (crop, n)
    src = io.open(f, encoding='utf-8').read() if os.path.exists(f) else ''
    h1 = re.search(r'<h1[^>]*>(.*?)</h1>', src, re.S)
    title = re.sub(r'<[^>]+>', '', h1.group(1)).strip() if h1 else ''
    crop_ar = CROP_AR.get(crop, crop)
    name = title.replace('في ' + crop_ar, '').strip() or title
    eid = (MAP.get(crop) or {}).get(str(n))
    e = None
    if eid:
        e = next((x for x in ((CONTENT.get(crop) or {}).get('entries') or []) if x.get('id') == eid), None)
    e = e or find_entry(crop, name) or {}
    k = kind_of(name, e)
    K = KIND[k]
    ep = [p for p in (e.get('products') or []) if isinstance(p, dict)]
    rows = []
    if not ep:
        rows = [r for r in LIB if r.get('crop') == crop_ar and norm(r.get('pest') or '') == norm(name)]
        if not rows:
            rows = [r for r in LIB if r.get('crop') == crop_ar and norm(name) in norm(r.get('pest') or '')]
    phis = [r['phi'] for r in rows if isinstance(r.get('phi'), int)] + [p['phi'] for p in ep if isinstance(p.get('phi'), int)]
    img = (e.get('img') or '').split('?')[0]
    if not (img and os.path.exists(img)):
        img = 'images/heroes/%s.jpg' % crop
    if not os.path.exists(img):
        img = ''
    ctrl = e.get('control') or {}
    if not isinstance(ctrl, dict):
        ctrl = {}

    if ep:
        prod_rows = ''.join(
            '<tr><td data-l="المستحضر"><b>%s</b>%s</td><td data-l="المادة الفعالة">%s</td><td data-l="المعدل">%s</td>'
            '<td data-l="فترة الأمان">%s</td><td data-l="صفحة">%s</td></tr>' % (
                esc(p.get('trade')), (' <span class="t-comp">%s%s</span>' % (esc(p.get('form') or ''), esc((' %s%%' % p['conc']) if p.get('conc') else ''))) if (p.get('form') or p.get('conc')) else '',
                esc(p.get('active')), esc(p.get('rate')),
                esc(p.get('phi') if p.get('phi') is not None else '—'), esc(p.get('page'))) for p in ep[:20])
        prod_block = ('<div class="tw"><table class="t"><thead><tr><th>المستحضر</th><th>المادة الفعالة</th><th>المعدل</th>'
                      '<th>فترة الأمان (يوم)</th><th>صفحة توصيات 2026</th></tr></thead><tbody>%s</tbody></table></div>'
                      % prod_rows)
        if len(ep) > 20:
            prod_block += '<p class="muted">و%d مستحضر تاني على نفس الآفة في <a href="products.html">دليل المستحضرات</a>.</p>' % (len(ep) - 20)
    else:
        prod_rows = ''.join(
            '<tr><td data-l="المستحضر"><b>%s</b></td><td data-l="المادة الفعالة">%s</td><td data-l="المعدل">%s</td>'
            '<td data-l="فترة الأمان">%s</td><td data-l="صفحة">%s</td></tr>' % (
                esc(r.get('trade')), esc(r.get('active')), esc(r.get('rate')),
                esc(r.get('phi') if r.get('phi') is not None else '—'), esc(r.get('book_page'))) for r in rows[:20])
        prod_block = ('<div class="tw"><table class="t"><thead><tr><th>المستحضر</th><th>المادة الفعالة</th><th>المعدل</th>'
                      '<th>فترة الأمان (يوم)</th><th>صفحة التوصيات</th></tr></thead><tbody>%s</tbody></table></div>'
                      % prod_rows) if rows else '<p class="muted">مفيش مستحضر مسجّل على «%s» على %s في جدول توصيات 2026. راجع <a href="products.html">دليل المستحضرات</a> وملصق العبوة.</p>' % (esc(name), esc(crop_ar))

    chem = ctrl.get('chemical') or ''
    facts = [('المحصول', crop_ar), ('نوع المسبب', K['label']),
             ('فترة الأمان', ('%d–%d يوم' % (min(phis), max(phis))) if phis else '—'),
             ('مستحضرات مسجّلة', str(len(rows)) if rows else '—')]

    page = '''<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>@@title@@ — الأعراض والمكافحة | اجرو تيك جروب</title>
<meta name="description" content="@@title@@ على @@crop@@: الأعراض، ظروف الإصابة، الوقاية، والمستحضرات المسجّلة بالمعدل وفترة الأمان — م. كريم ربيع.">
<link rel="stylesheet" href="fonts/cairo.css?v=573">
<style>
:root{--a:@@accent@@;--ink:#2a1d18;--paper:#fffaf4;--line:rgba(42,29,24,.14);--green:#0b2e22;--gold:#c8a24a}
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
.checks{display:grid;grid-template-columns:1fr;gap:8px}
@media(min-width:700px){.checks{grid-template-columns:1fr 1fr}}
.chk{display:block;background:var(--paper);border:1.5px solid var(--line);border-radius:14px;padding:11px 13px;text-decoration:none;color:inherit}
.chk b{display:block;font-size:14.5px;color:var(--green)}
.chk span{font-size:12.5px;color:#7b6a62}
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
  <nav><a href="crops.html">المحاصيل</a> <a href="diseases-index.html">فهرس الأمراض</a> <a href="products.html">المستحضرات</a> <a href="videos.html">الفيديوهات</a> <a href="guide.html">دليل المبيدات</a> <a href="deficiency.html?v=567" style="color:#facc15">نقص العناصر</a> <a href="images.html?v=568">مكتبة الصور</a> <a href="diseases.html">أمراض من المراجع</a></nav>
</div></header>

<div class="hero">@@imgtag@@<div class="in"><div class="w">
  <span class="kick">@@icon@@ @@kindlabel@@</span>
  <h1>@@title@@</h1>
  <p>@@lead@@</p>
  <div class="facts">@@facts@@</div>
</div></div></div>

<div class="w">
  <section class="s"><h2>الأعراض اللي تشوفها</h2><div class="card">@@symptoms@@</div></section>
  <section class="s"><h2>@@s2@@</h2><div class="card">@@timing@@</div></section>
  <section class="s"><h2>@@s3@@</h2><div class="card">@@cultural@@</div></section>
  <section class="s"><h2>@@s4@@</h2><div class="card">@@bio@@</div></section>
  <section class="s"><h2>المستحضرات المسجّلة</h2>@@prod@@@@chem@@</section>
  <section class="s"><h2>قبل ما ترش</h2><div class="checks">
    <a class="chk" href="phi.html"><b>فترة الأمان كام يوم؟</b><span>احسب آخر يوم رش قبل الحصاد.</span></a>
    <a class="chk" href="mix.html"><b>الخلط صح؟</b><span>قواعد الخلط قبل ما تحط حاجة في التنك.</span></a>
    <a class="chk" href="spray.html"><b>المعدل على مساحتك؟</b><span>حاسبة محلول الرش.</span></a>
    <a class="chk" href="mistakes.html"><b>أخطاء بتتكرر</b><span>أخطاء الرش اللي بتضيّع فلوس.</span></a>
  </div>
  <div class="nav-links"><a href="crop-@@cropkey@@.html">ملف @@crop@@ كامل</a><a href="diseases-index.html">فهرس الأمراض</a><a href="library.html">مكتبة الأمراض</a></div>
  <div class="sign"><div><b>م. كريم ربيع</b><span>مهندس مكافحة آفات — اجرو تيك جروب</span></div><div>@@crop@@</div></div>
  <p class="muted" style="margin-top:10px">كل الأرقام منقولة من بيانات الموقع (توصيات لجنة مبيدات الآفات الزراعية — إصدار ٢٠٢٦). اللي مش موجود في البيانات مكتوب «—» ومش بنحسبه بالنيابة. راجع ملصق العبوة ورقم التسجيل قبل أي استخدام.</p>
</div>

<footer><div class="w"><a href="index.html">الرئيسية</a><a href="crops.html">المحاصيل</a><a href="sections.html">كل الأقسام</a> · <a href="videos.html">الفيديوهات</a> <a href="guide.html">دليل المبيدات</a> <a href="deficiency.html?v=567" style="color:#facc15">نقص العناصر</a></div></footer>
<script src="js/all-sections.js?v=573" defer></script>
<script src="js/pwa-install.js?v=573" defer></script>
<script>if("serviceWorker" in navigator){window.addEventListener("load",function(){navigator.serviceWorker.register("sw.js?v=573").catch(function(){})})}</script>
<script src="js/img-zoom.js?v=1" defer></script>
</body>
</html>
'''
    vals = dict(
        title=esc(title or name), crop=esc(crop_ar), cropkey=crop, accent=K['accent'], icon=K['icon'],
        kindlabel=K['label'], lead=esc(K['lead']),
        imgtag=('<img src="%s" alt="%s" loading="eager">' % (esc(img), esc(name))) if img else '',
        facts=''.join('<div class="f"><b>%s</b><span>%s</span></div>' % (esc(v), esc(l)) for l, v in facts),
        symptoms=paras(e.get('symptoms')), timing=paras(e.get('timing')),
        cultural=paras(ctrl.get('cultural')), bio=paras(ctrl.get('biological')),
        s2=K['s2'], s3=K['s3'], s4=K['s4'], prod=prod_block,
        chem=('<p class="muted" style="margin-top:8px">%s</p>' % esc(chem)) if chem else '')
    out = page
    for k2, v in vals.items():
        out = out.replace('@@%s@@' % k2, str(v))
    io.open(f, 'w', encoding='utf-8').write(out)
    return f, len(out), bool(e), k, len(rows)


if __name__ == '__main__':
    made = []
    for crop, a, b in PAGES:
        for n in range(a, b + 1):
            made.append(build(crop, n))
    for f, size, found, k, rows in made:
        print('%-28s %6d  entry=%-5s kind=%-7s rows=%d' % (f, size, found, k, rows))
