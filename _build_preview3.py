# -*- coding: utf-8 -*-
"""Build preview3 — version B (template2 structure) as 30 real .html pages with our content.
Nothing is published: output stays on the preview branch."""
import base64, json, os, re

ROOT = '/downloads/hv2'
OUT = ROOT + '/preview3'
ASSETS = OUT + '/assets'
os.makedirs(ASSETS, exist_ok=True)

LIVE = 'https://karim-rabie-4172.github.io/agrotech-diagnose/'
PAGES = [
    ('home', 'الرئيسية'), ('about', 'من نحن'), ('services', 'حلولنا'),
    ('diseases', 'أمراض النبات'), ('pests', 'مكافحة الآفات'), ('crops', 'دليل المحاصيل'),
    ('formulations', 'المستحضرات'), ('irac', 'إدارة المقاومة IRAC'), ('articles', 'المقالات'),
    ('consultation', 'اطلب استشارة'), ('contact', 'اتصل بنا'),
    ('tomato', 'أمراض الطماطم'), ('potato', 'أمراض البطاطس'), ('wheat', 'أمراض القمح'),
    ('citrus', 'أمراض الموالح'), ('corn', 'الذرة'), ('cotton', 'القطن'), ('cucumber', 'الخيار'),
    ('eggplant', 'الباذنجان'), ('faba', 'الفول البلدي'), ('grapes', 'العنب'), ('mango', 'المانجو'),
    ('onion', 'البصل'), ('pepper', 'الفلفل'), ('rice', 'الأرز'), ('strawberry', 'الفراولة'),
    ('olive', 'الزيتون'), ('sugarcane', 'قصب السكر'), ('beet', 'بنجر السكر'), ('banana', 'الموز'),
    ('guava', 'الجوافة'), ('pomegranate', 'الرمان'), ('palm', 'النخيل'),
    ('leafy', 'الورقيات'), ('herbs', 'الأعشاب'),
    ('nutrition', 'التسميد'), ('irrigation', 'أنظمة الري'), ('seeds', 'البذور والتقاوي'),
    ('organic', 'الزراعة العضوية'), ('smart', 'الزراعة الذكية'),
]
ROUTE_NO = {r: i + 1 for i, (r, _) in enumerate(PAGES)}
ROUTE_TITLE = dict(PAGES)

# ---------------- shell ----------------
src = open('/downloads/template3-813a9daa.html', encoding='utf-8', errors='ignore').read()
styles = re.findall(r'<style[^>]*>(.*?)</style>', src, re.S)
css = styles[0]
header = src[src.find('<header'):src.find('</header>') + 9]
footer = src[src.find('<footer'):src.find('</footer>') + 9]

counter = [0]


def strip_b64(text):
    def rep(m):
        counter[0] += 1
        ext = 'png' if m.group(1) == 'png' else 'jpg'
        name = 'shell-%02d.%s' % (counter[0], ext)
        try:
            open(ASSETS + '/' + name, 'wb').write(base64.b64decode(m.group(2)))
        except Exception:
            return m.group(0)
        return 'assets/' + name
    return re.sub(r'data:image/(png|jpeg|jpg);base64,([A-Za-z0-9+/=]+)', rep, text)


header = strip_b64(header)
footer = strip_b64(footer)
css = strip_b64(css)


def relink(t):
    for r, _ in PAGES:
        t = t.replace('href="#/%s"' % r, 'href="%s.html"' % r)
    t = t.replace('href="#/home"', 'href="home.html"')
    return t


header = relink(header)
LOGO = re.search(r'assets/shell-0[0-9]\.(?:png|jpg)', header)
LOGO = LOGO.group(0) if LOGO else 'assets/shell-01.png'
footer = ''

# nav panel: keep template list but make sure our 30 routes are all linked there
panel_links = ''.join(
    '<a href="%s.html"><b>%d</b><span>%s</span></a>' % (r, ROUTE_NO[r], t) for r, t in PAGES)
header = re.sub(r'(<nav id="mobileMenu"[^>]*>).*?(</nav>)',
                lambda m: m.group(1) + panel_links + m.group(2), header, count=1, flags=re.S)
header = header.replace('حماية النبات • ذاكة المحاصيل', 'تشخيص • مكافحة • إرشاد')
header = header.replace('حماية النبات • ذكاء المحاصيل', 'تشخيص • مكافحة • إرشاد')
header = header.replace('>GROUP<', '>جروب<')
NAV_ITEMS = [('home', 'الرئيسية'), ('about', 'من نحن'), ('diseases', 'أمراض النبات'),
             ('pests', 'مكافحة الآفات'), ('crops', 'دليل المحاصيل'), ('formulations', 'المستحضرات'),
             ('articles', 'المقالات'), ('contact', 'اتصل بنا')]
nav_html = ''.join('<a href="%s.html">%s</a>' % (r, t) for r, t in NAV_ITEMS)
header = re.sub(r'(<nav class="main"[^>]*>).*?(</nav>)',
                lambda m: m.group(1) + nav_html + m.group(2), header, count=1, flags=re.S)
header = header.replace('استشارة مجانية ←', 'اطلب استشارة ←')

OVERRIDE = """
.page{display:block!important}
#editbar,.editbar{display:none!important}
#editbar{display:none!important}
.phero .wrap{max-width:1180px}
.cards{display:grid;gap:12px;grid-template-columns:repeat(auto-fill,minmax(150px,1fr))}
.cards .am-card{margin:0}
.cards .am-body h3{font-size:.98rem}
.cards .am-body p{font-size:.82rem;color:var(--muted);display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
.stats{display:grid;gap:12px;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));margin:22px 0}
.stat{background:#fff;border:1px solid var(--line);border-radius:14px;padding:14px;text-align:center;box-shadow:var(--shadow)}
.stat b{display:block;font-size:1.7rem;color:var(--green)}
.stat span{font-size:.82rem;color:var(--muted)}
.tools{display:grid;gap:14px;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));margin:18px 0}
.tool{background:#fff;border:1px solid var(--line);border-radius:16px;padding:16px;box-shadow:var(--shadow)}
.tool h3{font-size:1.05rem;margin-bottom:6px;color:var(--deep)}
.tool p{font-size:.86rem;color:var(--muted);margin-bottom:10px}
.tool a{display:inline-block;background:var(--green);color:#fff;border-radius:999px;padding:.45rem 1rem;font-size:.85rem;font-weight:700}
table.tb{width:100%;border-collapse:collapse;background:#fff;border-radius:14px;overflow:hidden;font-size:.86rem;box-shadow:var(--shadow)}
table.tb th,table.tb td{padding:9px 11px;border-bottom:1px solid var(--line);text-align:right;vertical-align:top}
table.tb th{background:var(--green-soft);color:var(--deep);font-size:.82rem}
.note{background:#fff8e8;border:1px solid #f0dcae;border-radius:12px;padding:12px 14px;font-size:.86rem;margin:14px 0}
.sec{padding:26px 0}
@media (max-width:1500px){header .btn-gold{display:none}}
header .nav{gap:.9rem}
.cards a.am-card{display:block;background:#fff;border:1px solid var(--line);border-radius:14px;overflow:hidden;box-shadow:var(--shadow)}
.cards a.am-card:hover{border-color:var(--gold)}
.cards a.am-card .am-media{aspect-ratio:4/3;background:var(--green-soft)}
.cards a.am-card .am-media img{width:100%;height:100%;object-fit:cover}
.cards a.am-card .am-body{padding:10px 12px}
.cards a.am-card .am-body h3{font-size:.95rem;color:var(--deep)}
.sec h2{font-size:1.35rem;color:var(--deep);margin-bottom:6px}
.sec .lead{color:var(--muted);font-size:.92rem;margin-bottom:16px}
"""
import re as _re
css = _re.sub(r'/\*.*?\*/', '', css, flags=_re.S)
css = _re.sub(r'\s*\n\s*', '', css)
css = _re.sub(r'\s{2,}', ' ', css)
css = css + OVERRIDE
open(ASSETS + '/site.css', 'w', encoding='utf-8').write(css)


def page(route, title, desc, h1, sub, body):
    crumb = ('<nav class="crumb" aria-label="مسار التنقل"><a href="home.html">الرئيسية</a> \u2039 <span>%s</span></nav>'
             % ROUTE_TITLE[route]) if route != 'home' else \
            '<nav class="crumb" aria-label="مسار التنقل"><span>الرئيسية</span></nav>'
    phero = ('<div class="phero"><div class="wrap phero-grid"><div>'
             '<span class="badge">صفحة %d من %d</span>%s'
             '<h1>%s</h1><p>%s</p></div></div></div>'
             % (ROUTE_NO[route], len(PAGES), crumb, h1, sub))
    doc = ('<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8">'
           '<meta name="viewport" content="width=device-width,initial-scale=1">'
           '<title>%s</title><meta name="description" content="%s">'
           '<link rel="stylesheet" href="assets/site.css">'
           '</head><body>%s<main>%s%s</main>%s</body></html>'
           % (title, desc, header, phero, body, footer))
    open(OUT + '/' + route + '.html', 'w', encoding='utf-8').write(doc)
    return len(doc)


# ---------------- data ----------------
idx = json.load(open(ROOT + '/data/amrad/index.json', encoding='utf-8'))
crops = idx['crops']
CROP_AR = {c['key']: c['ar'] for c in crops}
CROP_N = {c['key']: c['n'] for c in crops}
amrad = json.load(open(ROOT + '/data/amrad.json', encoding='utf-8'))['sections']
season = json.load(open(ROOT + '/data/crop-season.json', encoding='utf-8'))
agro = json.load(open(ROOT + '/data/crop-agro.json', encoding='utf-8'))
fert = json.load(open(ROOT + '/data/fertilization.json', encoding='utf-8'))['crops']
articles = json.load(open(ROOT + '/data/daily-articles.json', encoding='utf-8'))['articles']
about = json.load(open(ROOT + '/data/about.json', encoding='utf-8'))
pest = json.load(open(ROOT + '/data/pesticides.json', encoding='utf-8'))
dossier = json.load(open(ROOT + '/data/crop-dossier.json', encoding='utf-8'))

TOTAL_CARDS = sum(CROP_N.values())
N_CROPS = len(crops)
N_ROWS = len(pest['rows'])
actives = set()
for r in pest['rows']:
    if isinstance(r, list) and len(r) > 1 and r[1]:
        actives.add(r[1].strip())
N_ACT = len(actives)




from PIL import Image as _Img

_DIMS = {}


def opt_src(p, size=320):
    p = p.strip().split('?')[0]
    if p.startswith('http'):
        return p, None, None
    base = os.path.splitext(os.path.basename(p))[0]
    src = os.path.join(ROOT, p)
    w = h = None
    if os.path.exists(src):
        key = (src, size)
        if key not in _DIMS:
            try:
                im = _Img.open(src)
                iw, ih = im.size
                le = max(iw, ih)
                if le > size:
                    r = size / float(le)
                    iw, ih = max(1, int(iw * r)), max(1, int(ih * r))
                _DIMS[key] = (iw, ih)
            except Exception:
                _DIMS[key] = (None, None)
        w, h = _DIMS[key]
    return 'images/opt/%s.webp' % base, w, h


def img(p, size=320):
    return opt_src(p, size)[0]


def img_tag(p, alt, size=320, lazy=True):
    src, w, h = opt_src(p, size)
    attrs = ' src="%s" alt="%s"' % (src, alt)
    if w and h:
        attrs += ' width="%d" height="%d"' % (w, h)
    if lazy:
        attrs += ' loading="lazy" decoding="async"'
    return '<img%s>' % attrs


def clean(t):
    t = re.sub(r'<[^>]+>', ' ', t or '')
    t = re.sub(r'\s+', ' ', t).strip()
    return t


FRAG = {'corn': 'maize', 'grapes': 'grape', 'beet': 'sugarbeet', 'palm': 'datepalm'}


def cards_from_fragment(key):
    path = ROOT + '/amrad-crop-%s.html' % FRAG.get(key, key)
    if not os.path.exists(path):
        return []
    f = open(path, encoding='utf-8').read()
    out = []
    for m in re.finditer(r'<article class="am-card"[^>]*data-name="([^"]*)"(.*?)</article>', f, re.S):
        name, body = m.group(1), m.group(2)
        im = re.search(r'class="am-main"[^>]*src="([^"]+)"', body)
        if not im:
            im = re.search(r'<img[^>]+src="([^"]+)"', body)
        desc = ''
        for pm in re.finditer(r'<p[^>]*>(.*?)</p>', body, re.S):
            t = clean(pm.group(1))
            if len(t) > 25 and not t.startswith('المصدر') and 'المصدر:' not in t[:30]:
                desc = (t[:150].rsplit(' ', 1)[0] + '…') if len(t) > 150 else t
                break
        out.append({'name': name, 'img': im.group(1) if im else '', 'desc': desc})
    return out


_eager = {'n': 0}


def card_html(c, crop_ar=''):
    media = ''
    if c.get('img'):
        _eager['n'] += 1
        media = '<div class="am-media">%s</div>' % img_tag(c['img'], c['name'], 320, lazy=_eager['n'] > 6)
    return ('<article class="am-card">%s<div class="am-body"><h3>%s</h3>%s</div></article>'
            % (media, c['name'], ('<p>%s</p>' % c['desc']) if c.get('desc') else ''))


def cardgrid(items, limit=24):
    if len(items) <= limit:
        return '<div class="cards">' + ''.join(items) + '</div>'
    head = ''.join(items[:limit])
    rest = ''.join(items[limit:])
    n = len(items) - limit
    return ('<div class="cards">' + head + '</div>'
            + '<div class="cards" id="moreCards" hidden>' + rest + '</div>'
            + '<p style="text-align:center;margin-top:16px"><button type="button" '
              'onclick="var m=document.getElementById(\'moreCards\');m.hidden=false;this.parentNode.remove()" '
              'style="background:var(--green);color:#fff;border:none;border-radius:999px;padding:.7rem 1.6rem;font-weight:800">'
              'اعرض المزيد (%d كارت)</button></p>' % n)


def stats_strip(items):
    return '<div class="stats">' + ''.join(
        '<div class="stat"><b>%s</b><span>%s</span></div>' % (n, l) for n, l in items) + '</div>'


def fmt(n):
    return '{:,}'.format(n).replace(',', '٬').translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))


def ar_num(n):
    return str(n).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))


built = []

Q_LINKS = ''.join('<li><a href="%s.html">%s</a></li>' % (r, t) for r, t in PAGES[:6])
S_LINKS = ''.join('<li><a href="%s.html">%s</a></li>' % (r, t) for r, t in PAGES[6:11])
footer = (
    '<footer><div class="wrap"><div class="foot-grid">'
    '<div><a class="brand" href="home.html"><img src="' + LOGO + '" alt="شعار اجروتيك جروب">'
    '<span class="bt"><b>اجرو<span>تيك</span></b><i>جروب</i><small>تشخيص • مكافحة • إرشاد</small></span></a>'
    '<p class="about">' + fmt(TOTAL_CARDS) + ' كارت مرض وآفة على ' + ar_num(N_CROPS) + ' محصول، وتوصيات مبيد مسجّلة بالجرعة وفترة ما قبل الحصاد.</p></div>'
    '<div><h4>روابط سريعة</h4><ul>' + Q_LINKS + '</ul></div>'
    '<div><h4>أقسامنا</h4><ul>' + S_LINKS + '</ul></div>'
    '<div><h4>تواصل</h4><ul><li><a href="tel:01101871185">01101871185</a></li>'
    '<li><a href="https://wa.me/201101871185">واتساب</a></li>'
    '<li><a href="mailto:kemorabiee4@gmail.com">kemorabiee4@gmail.com</a></li></ul></div>'
    '</div></div><div class="foot-bottom"><div class="wrap">'
    '<span>© 2025 اجروتيك جروب. كل الحقوق محفوظة.</span>'
    '<span class="motto">تشخيص قبل الرش</span>'
    '</div></div></footer>'
)

# ---------------- home ----------------
top_crops = sorted(crops, key=lambda c: -c['n'])[:12]
feat = []
for c in top_crops:
    im = ''
    for s in amrad:
        for card in s['cards']:
            if card.get('crop') == c['ar']:
                pass
    rk = {'maize': 'corn', 'grape': 'grapes'}.get(c['key'], c['key'])
    href = ('%s.html' % rk) if rk in ROUTE_NO else ('%samrad-crop-%s.html' % (LIVE, c['key']))
    _cs = cards_from_fragment(rk)
    _im = next((img(c['img']) for c in _cs if c.get('img')), '')
    media = ('<div class="am-media"><img src="%s" alt="%s"></div>' % (_im, c['ar'])) if _im else ''
    feat.append('<a class="am-card" href="%s">%s<div class="am-body"><h3>%s</h3><p>%s كارت مرض وآفة</p></div></a>'
                % (href, media, c['ar'], ar_num(c['n'])))
sec_counts = ''.join('<div class="stat"><b>%s</b><span>%s</span></div>' % (ar_num(len(s['cards'])), s['title'])
                     for s in amrad)
home_body = """
<section class="sec"><div class="wrap">
  <div class="hero-copy"><h2 style="font-size:1.55rem;margin-bottom:8px">%s</h2><p class="sub">%s</p>
  <p><a class="btn" href="crops.html">دليل المحاصيل</a> <a class="btn ghost" href="diseases.html">أمراض النبات</a></p></div>
  %s
  <div class="tools">
    <div class="tool"><h3>حاسبة محلول الرش</h3><p>تحسب كمية المبيد والماء على مساحة الفدان أو عدد اللترات، مع الجرعة الموصى بها.</p><a href="%sspray-calculator.html">افتح الحاسبة</a></div>
    <div class="tool"><h3>المشخص</h3><p>تختار المحصول والعرض اللي شايفه، وتوصل للأمراض المرشحة بالصور.</p><a href="%smoshakhis.html">افتح المشخص</a></div>
    <div class="tool"><h3>مكتبة المبيدات</h3><p>%s توصية مسجّلة و%s مادة فعالة، بالجرعة وفترة ما قبل الحصاد.</p><a href="%spesticides.html">افتح المكتبة</a></div>
  </div>
  <h2>أكثر المحاصيل تغطية</h2><p class="lead">مرتبة بعدد كروت الأمراض والآفات اللي عليها صور وأعراض.</p>
  <div class="cards">%s</div>
  <h2 style="margin-top:26px">الأمراض حسب النوع</h2><p class="lead">%s</p>
  <div class="stats">%s</div>
</div></section>
""" % ('أمراض وآفات المحاصيل — بالصور والأعراض وبرنامج المكافحة',
       'موقع مبني على التشخيص: %s كارت مرض وآفة على %s محصول، و%s توصية مبيد مسجّلة. مفيش رشة من غير تشخيص، ومفيش جرعة من غير مصدر.' % (fmt(TOTAL_CARDS), ar_num(N_CROPS), fmt(N_ROWS)),
       stats_strip([(ar_num(TOTAL_CARDS), 'كارت مرض وآفة'), (ar_num(N_CROPS), 'محصول مغطى'), (fmt(N_ROWS), 'توصية مبيد'), (ar_num(N_ACT), 'مادة فعالة')]),
       LIVE, LIVE, fmt(N_ROWS), ar_num(N_ACT), LIVE,
       ''.join(feat),
       'كل كارت متصنّف: فطري، بكتيري، فيروسي، نيماتودا، حشرات، نقص عناصر، وغيرها.',
       sec_counts)
built.append(('home', page('home', 'اجرو تيك جروب — أمراض وآفات المحاصيل بالصور والمكافحة',
                           'أمراض وآفات %s محصول بالصور والأعراض وتوصيات المكافحة المسجّلة.' % ar_num(N_CROPS),
                           'زراعة مبنية على تشخيص، مش على تخمين', 'كل محصول في الموقع: كروت أمراض بصور حقيقية، أعراض، ومبيدات مسجّلة بالجرعة.', home_body)))

# ---------------- crop pages ----------------
CROP_PAGES = ['tomato', 'potato', 'wheat', 'citrus', 'corn', 'cotton', 'cucumber', 'eggplant',
              'faba', 'grapes', 'mango', 'onion', 'pepper', 'rice', 'strawberry', 'olive',
              'sugarcane', 'beet', 'banana', 'guava', 'pomegranate', 'palm']
for key in CROP_PAGES:
    cs = cards_from_fragment(key)
    ar = CROP_AR.get(key, ROUTE_TITLE[key])
    s = season.get(key, {})
    body = '<section class="sec"><div class="wrap">'
    body += stats_strip([(ar_num(len(cs) or CROP_N.get(key, 0)), 'كارت مرض وآفة'), (ar_num(len(set(c['name'] for c in cs))), 'اسم مرض/آفة')])
    if s.get('season'):
        body += '<div class="note"><b>المواعيد:</b> %s</div>' % s['season']
    body += '<h2>كروت %s</h2><p class="lead">اضغط على أي كارت في النسخة النهائية تفتح صفحة المرض بالأعراض والمبيدات.</p>' % ar
    body += cardgrid([card_html(c, ar) for c in cs])
    body += '<p style="margin-top:18px"><a class="btn ghost" href="%samrad-crop-%s.html">الصفحة الكاملة على الموقع الحالي</a></p>' % (LIVE, FRAG.get(key, key))
    body += '</div></section>'
    built.append((key, page(key, '%s — %s كارت مرض وآفة بالصور | اجرو تيك جروب' % (ar, ar_num(len(cs))),
                            'أمراض وآفات %s بالصور والأعراض وتوصيات المكافحة.' % ar,
                            'أمراض %s' % ar, '%s كارت بالصور والأعراض.' % ar_num(len(cs)), body)))

# ---------------- crops index ----------------
cg = []
ROUTE_OF = {'maize': 'corn', 'grape': 'grapes', 'sugarbeet': 'beet', 'datepalm': 'palm'}
for c in sorted(crops, key=lambda x: -x['n']):
    rk = ROUTE_OF.get(c['key'], c['key'])
    link = ('%s.html' % rk) if rk in CROP_PAGES else ('%samrad-crop-%s.html' % (LIVE, c['key']))
    cg.append('<a class="am-card" href="%s"><div class="am-body"><h3>%s</h3><p>%s كارت</p></div></a>' % (link, c['ar'], ar_num(c['n'])))
body = ('<section class="sec"><div class="wrap">'
        + stats_strip([(ar_num(N_CROPS), 'محصول في الدليل'), (ar_num(TOTAL_CARDS), 'كارت مرض وآفة')])
        + '<h2>كل المحاصيل</h2><p class="lead">%s محصول، مرتبة بعدد الكروت. المحاصيل اللي ليها صفحة في النسخة الجديدة بتفتح هنا، والباقي على الموقع الحالي.</p>' % ar_num(N_CROPS)
        + '<div class="cards">' + ''.join(cg) + '</div></div></section>')
built.append(('crops', page('crops', 'دليل المحاصيل — %s محصول | اجرو تيك جروب' % ar_num(N_CROPS),
                            'دليل %s محصول مع عدد كروت الأمراض والآفات لكل محصول.' % ar_num(N_CROPS),
                            'دليل المحاصيل', '%s محصول، و%s كارت مرض وآفة.' % (ar_num(N_CROPS), ar_num(TOTAL_CARDS)), body)))

# ---------------- diseases ----------------
ds = ''
for s in amrad:
    picks = [c for c in s['cards'] if c.get('img')][:6]
    ds += '<h2 style="margin-top:24px">%s <span style="color:var(--muted);font-size:.9rem">(%s كارت)</span></h2>' % (s['title'], ar_num(len(s['cards'])))
    ds += '<p class="lead">%s</p>' % (s.get('desc') or '')
    ds += cardgrid([card_html({'name': c['name'], 'img': c['img'], 'desc': clean(c.get('symptoms', '')).split('\n')[0][:150]}) for c in picks])
body = '<section class="sec"><div class="wrap">' + stats_strip(
    [(ar_num(TOTAL_CARDS), 'كارت مرض'), (ar_num(len(amrad)), 'تصنيف')]) + ds + '</div></section>'
built.append(('diseases', page('diseases', 'أمراض النبات — %s كارت بالصور | اجرو تيك جروب' % ar_num(TOTAL_CARDS),
                               'أمراض النبات بالصور والأعراض، مصنفة فطري وبكتيري وفيروسي ونيماتودا ونقص عناصر.',
                               'أمراض النبات', '%s كارت في %s تصنيف.' % (ar_num(TOTAL_CARDS), ar_num(len(amrad))), body)))

# ---------------- pests ----------------
agg = {}
for ck, v in dossier.items():
    for kind in ('insects', 'mites', 'weeds', 'nematodes', 'pests'):
        for p in v.get('sections', {}).get(kind, []):
            nm = p.get('name')
            if not nm:
                continue
            a = agg.setdefault(nm, {'crops': set(), 'n': 0})
            a['crops'].add(v.get('name') or ck)
            a['n'] += len(p.get('products') or [])
rows = sorted(agg.items(), key=lambda kv: (-len(kv[1]['crops']), -kv[1]['n']))[:60]
tbl = ''.join('<tr><td>%s</td><td>%s</td><td>%s</td></tr>' % (nm, ar_num(len(a['crops'])), ar_num(a['n'])) for nm, a in rows)
body = ('<section class="sec"><div class="wrap">'
        + stats_strip([(ar_num(len(agg)), 'آفة في الفهرس'), (ar_num(len(dossier)), 'محصول ببرنامج مكافحة')])
        + '<h2>الآفات الأكثر انتشارًا</h2><p class="lead">الآفة وعدد المحاصيل اللي بتهاجمها وعدد التوصيات المسجّلة عليها.</p>'
        + '<table class="tb"><thead><tr><th>الآفة</th><th>محاصيل</th><th>توصيات</th></tr></thead><tbody>' + tbl + '</tbody></table>'
        + '<p style="margin-top:16px"><a class="btn ghost" href="%spests.html">صفحة الآفات الكاملة</a></p>' % LIVE
        + '</div></section>')
built.append(('pests', page('pests', 'مكافحة الآفات — %s آفة | اجرو تيك جروب' % ar_num(len(agg)),
                            'فهرس الآفات وعدد المحاصيل والتوصيات المسجلة لكل آفة.',
                            'مكافحة الآفات', '%s آفة على %s محصول.' % (ar_num(len(agg)), ar_num(len(dossier))), body)))

# ---------------- formulations ----------------
by_crop = {}
for r in pest['rows']:
    c = (r[2] or '').strip() if isinstance(r, list) and len(r) > 2 else ''
    if c:
        by_crop[c] = by_crop.get(c, 0) + 1
top = sorted(by_crop.items(), key=lambda kv: -kv[1])[:15]
tbl = ''.join('<tr><td>%s</td><td>%s</td></tr>' % (c, fmt(n)) for c, n in top)
body = ('<section class="sec"><div class="wrap">'
        + stats_strip([(fmt(N_ROWS), 'توصية مسجّلة'), (ar_num(len(by_crop)), 'محصول'), (ar_num(N_ACT), 'مادة فعالة')])
        + '<h2>التوصيات حسب المحصول</h2><p class="lead">من توصيات لجنة مبيدات الآفات الزراعية.</p>'
        + '<table class="tb"><thead><tr><th>المحصول</th><th>توصيات</th></tr></thead><tbody>' + tbl + '</tbody></table>'
        + '<p style="margin-top:16px"><a class="btn" href="%spesticides.html">افتح مكتبة المبيدات</a></p>' % LIVE
        + '</div></section>')
built.append(('formulations', page('formulations', 'المستحضرات والمبيدات — %s توصية | اجرو تيك جروب' % fmt(N_ROWS),
                                   'توصيات المبيدات المسجلة بالجرعة وفترة ما قبل الحصاد.',
                                   'المستحضرات والمبيدات', '%s توصية و%s مادة فعالة.' % (fmt(N_ROWS), ar_num(N_ACT)), body)))

# ---------------- irac ----------------
gc = {}
for r in pest['rows']:
    if isinstance(r, list) and len(r) > 1 and r[1]:
        gc[r[1].strip()] = gc.get(r[1].strip(), 0) + 1
gtop = sorted(gc.items(), key=lambda kv: -kv[1])[:20]
tbl = ''.join('<tr><td>%s</td><td>%s</td></tr>' % (g, fmt(n)) for g, n in gtop)
body = ('<section class="sec"><div class="wrap">'
        + stats_strip([(ar_num(len(gc)), 'مادة فعالة')])
        + '<h2>أكثر المواد الفعالة تكرارًا</h2><p class="lead">عدد التوصيات المسجّلة لكل مادة فعالة. تدوير المادة الفعالة هو اللي بيقلل بناء المقاومة.</p>'
        + ('<table class="tb"><thead><tr><th>المادة الفعالة</th><th>توصيات</th></tr></thead><tbody>' + tbl + '</tbody></table>'
           if gtop else '<div class="note">بيانات المجموعة مش متاحة في نسخة المعاينة.</div>')
        + '<p style="margin-top:16px"><a class="btn ghost" href="%sirac.html">صفحة IRAC على الموقع</a></p>' % LIVE
        + '</div></section>')
built.append(('irac', page('irac', 'إدارة المقاومة IRAC | اجرو تيك جروب',
                           'مجموعات المادة الفعالة وعدد التوصيات في كل مجموعة.',
                           'إدارة المقاومة (IRAC)', 'تدوير المجموعات الفعالة يقلل بناء المقاومة.', body)))

# ---------------- articles ----------------
ag = ''.join('<a class="am-card" href="%sarticle-%s.html"><div class="am-body"><h3>%s</h3><p>%s</p></div></a>'
             % (LIVE, a['id'], a['title'], clean(a.get('lead', ''))[:140]) for a in articles[:24])
body = ('<section class="sec"><div class="wrap">'
        + stats_strip([(ar_num(len(articles)), 'مقال')])
        + '<h2>أحدث المقالات</h2><p class="lead">مقالات مكتوبة من بيانات الموقع وأدلة الزراعة.</p>'
        + '<div class="cards">' + ag + '</div></div></section>')
built.append(('articles', page('articles', 'المقالات — %s مقال | اجرو تيك جروب' % ar_num(len(articles)),
                               'مقالات عن أمراض وآفات المحاصيل والمكافحة.',
                               'المقالات', '%s مقال.' % ar_num(len(articles)), body)))

# ---------------- about ----------------
pf = about['profile']
bio = ''.join('<p style="margin-bottom:10px">%s</p>' % b for b in pf.get('bio', []))
ed = pf.get('education', {})
body = ('<section class="sec"><div class="wrap">'
        + stats_strip([(ar_num(s['n']), s['label']) for s in about['stats']])
        + '<h2>%s — %s</h2>' % (pf['name'], pf.get('role', ''))
        + bio
        + '<div class="note">%s</div>' % pf.get('rule', '')
        + '<h2 style="margin-top:22px">التعليم</h2><p>%s — %s، %s، تخرج %s%s</p>'
        % (ed.get('degree', ''), ed.get('department', ''), ed.get('faculty', ''), ed.get('graduation_year', ''),
           (' — ' + ed['grade']) if ed.get('grade') else '')
        + '</div></section>')
built.append(('about', page('about', 'من نحن — كريم ربيع | اجرو تيك جروب',
                            'مهندس مكافحة آفات، تشخيص أمراض وآفات المحاصيل وبناء برامج رش.',
                            'من نحن', 'مين اللي بيبني المحتوى ده.', body)))

# ---------------- services ----------------
body = ('<section class="sec"><div class="wrap">'
        '<h2>اللي بيقدمه الموقع</h2>'
        '<div class="tools">'
        '<div class="tool"><h3>تشخيص بالصور</h3><p>%s كارت مرض وآفة على %s محصول، بأعراض مكتوبة من الأدلة والنشرات.</p><a href="diseases.html">أمراض النبات</a></div>'
        '<div class="tool"><h3>برنامج رش</h3><p>توصيات مسجّلة بالجرعة وفترة ما قبل الحصاد، مع حاسبة محلول.</p><a href="formulations.html">المستحضرات</a></div>'
        '<div class="tool"><h3>استشارة</h3><p>تبعت صورة المحصول والمشكلة، ويترد عليك بالتشخيص والخطوة العملية.</p><a href="consultation.html">اطلب استشارة</a></div>'
        '</div></div></section>') % (fmt(TOTAL_CARDS), ar_num(N_CROPS))
built.append(('services', page('services', 'خدماتنا | اجرو تيك جروب', 'تشخيص وبرنامج رش واستشارة.',
                               'خدماتنا', 'ثلاث حاجات: تشخيص، برنامج، متابعة.', body)))

# ---------------- consultation ----------------
body = ('<section class="sec"><div class="wrap">'
        '<div class="note">الفورم جاهز للتصميم بس، مفيش إرسال لحد ما الموقع يتنشر. للتواصل دلوقتي: %s أو واتساب %s.</div>'
        '<form class="tool" onsubmit="return false"><h3>اطلب استشارة</h3>'
        '<p>المحصول</p><input style="width:100%%;padding:.6rem;border:1px solid var(--line);border-radius:10px" placeholder="مثال: طماطم">'
        '<p style="margin-top:10px">المشكلة</p><textarea style="width:100%%;min-height:110px;padding:.6rem;border:1px solid var(--line);border-radius:10px" placeholder="اكتب اللي شايفه على المحصول"></textarea>'
        '<p style="margin-top:10px">صورة</p><input type="file" accept="image/*">'
        '<p style="margin-top:12px"><button type="button" style="background:var(--green);color:#fff;border:none;border-radius:999px;padding:.6rem 1.4rem;font-weight:700">إرسال</button></p>'
        '</form></div></section>') % ('kemorabiee4@gmail.com', '01101871185')
built.append(('consultation', page('consultation', 'اطلب استشارة | اجرو تيك جروب',
                                   'ابعت صورة المحصول والمشكلة ويترد عليك بالتشخيص.',
                                   'اطلب استشارة', 'صورة واضحة + وصف قصير = تشخيص أسرع.', body)))

# ---------------- contact ----------------
body = ('<section class="sec"><div class="wrap">'
        '<table class="tb"><tbody>'
        '<tr><th>موبايل / واتساب</th><td><a href="tel:01101871185">01101871185</a> — <a href="https://wa.me/201101871185">واتساب</a></td></tr>'
        '<tr><th>إيميل</th><td><a href="mailto:kemorabiee4@gmail.com">kemorabiee4@gmail.com</a></td></tr>'
        '</tbody></table>'
        '<div class="note" style="margin-top:14px">مفيش عناوين أو مواعيد عمل مخترعة. أي بيانات تانية تتحط من صاحب الموقع.</div>'
        '</div></section>')
built.append(('contact', page('contact', 'اتصل بنا | اجرو تيك جروب', 'موبايل وواتساب وإيميل.',
                              'اتصل بنا', 'التواصل المباشر.', body)))

# ---------------- nutrition ----------------
rows = ''
for c in fert:
    prog = c.get('program') or []
    tr = ''.join('<tr><td>%s</td><td>%s</td></tr>' % (p.get('stage', ''), p.get('treatment', '')) for p in prog)
    rows += '<h2 style="margin-top:22px">%s</h2>' % c.get('crop_ar', '')
    rows += '<p class="lead">وحدات آزوت للفدان: %s</p>' % (ar_num(c['n_units_per_feddan']) if c.get('n_units_per_feddan') else 'غير مذكور في النشرة')
    rows += '<table class="tb"><thead><tr><th>المرحلة</th><th>الإضافة</th></tr></thead><tbody>%s</tbody></table>' % tr
body = ('<section class="sec"><div class="wrap">'
        + stats_strip([(ar_num(len(fert)), 'محصول ببرنامج تسميد')])
        + '<p class="lead">معدلات التسميد وتوقيت الإضافة كما وردت في النشرات.</p>'
        + rows + '</div></section>')
built.append(('nutrition', page('nutrition', 'التسميد — %s محصول | اجرو تيك جروب' % ar_num(len(fert)),
                                'معدلات التسميد وتوقيت الإضافة من نشرات الإرشاد.',
                                'التسميد', 'برامج تسميد من نشرات الإرشاد الزراعي.', body)))

# ---------------- irrigation ----------------
irr = {}
for ck, v in agro.items():
    rs = [r for r in v.get('rows', []) if 'ري' in r.get('label', '')]
    if rs:
        irr[ck] = (v.get('name') or ck, rs)
blocks = ''
for ck, (nm, rs) in irr.items():
    blocks += '<h2 style="margin-top:22px">%s</h2>' % nm
    blocks += '<table class="tb"><tbody>' + ''.join(
        '<tr><th style="width:150px">%s</th><td>%s</td></tr>' % (r['label'], '<br>'.join(r.get('items', []))) for r in rs) + '</tbody></table>'
body = ('<section class="sec"><div class="wrap">'
        + stats_strip([(ar_num(len(irr)), 'محصول فيه بيانات ري')])
        + '<p class="lead">الري كما ورد في أدلة المحاصيل: البرنامج والكميات.</p>' + blocks + '</div></section>')
built.append(('irrigation', page('irrigation', 'أنظمة الري — %s محصول | اجرو تيك جروب' % ar_num(len(irr)),
                                 'برامج الري والكميات لكل محصول من أدلة الزراعة.',
                                 'أنظمة الري', 'الري من أدلة المحاصيل.', body)))

# ---------------- seeds ----------------
blocks = ''
for k, v in season.items():
    blocks += '<h2 style="margin-top:22px">%s</h2>' % v.get('name', k)
    if v.get('season'):
        blocks += '<div class="note"><b>المواعيد:</b> %s</div>' % v['season']
    if v.get('water'):
        blocks += '<p class="lead">%s</p>' % v['water']
    if v.get('tips'):
        blocks += '<ul style="font-size:.9rem;color:var(--ink)">' + ''.join('<li>%s</li>' % t for t in v['tips']) + '</ul>'
body = ('<section class="sec"><div class="wrap">'
        + stats_strip([(ar_num(len(season)), 'محصول بمواعيد زراعة')])
        + blocks + '</div></section>')
built.append(('seeds', page('seeds', 'البذور والتقاوي ومواعيد الزراعة — %s محصول | اجرو تيك جروب' % ar_num(len(season)),
                            'مواعيد الزراعة والتقاوي والاحتياج المائي لكل محصول.',
                            'البذور والتقاوي', 'مواعيد الزراعة من أدلة المحاصيل.', body)))


# ---------------- leafy / herbs (aggregate) ----------------
def aggregate_page(route, title_ar, keys, intro):
    all_cards = []
    for k in keys:
        if k not in CROP_AR:
            continue
        for c in cards_from_fragment(k):
            c2 = dict(c)
            c2['desc'] = (CROP_AR[k] + ' — ' + (c.get('desc') or ''))[:160]
            all_cards.append(c2)
    body = ('<section class="sec"><div class="wrap">'
            + stats_strip([(ar_num(len(all_cards)), 'كارت مرض وآفة'), (ar_num(len(keys)), 'محصول')])
            + '<p class="lead">%s</p>' % intro
            + cardgrid([card_html(c) for c in all_cards])
            + '</div></section>')
    built.append((route, page(route, '%s — %s كارت | اجرو تيك جروب' % (title_ar, ar_num(len(all_cards))),
                              '%s: أمراض وآفات بالصور والأعراض.' % title_ar,
                              title_ar, '%s كارت على %s محصول.' % (ar_num(len(all_cards)), ar_num(len(keys))), body)))


aggregate_page('leafy', 'الورقيات',
               ['lettuce', 'spinach', 'chard', 'arugula', 'celery', 'parsley', 'coriander', 'dill'],
               'كل كروت أمراض وآفات الورقيات في مكان واحد، بصور الأعراض واسم المحصول على كل كارت.')

_herb_keys = [k for k in ['coriander', 'dill', 'parsley', 'cumin', 'anise', 'fennel', 'mint', 'sage'] if k in CROP_AR]
aggregate_page('herbs', 'الأعشاب', _herb_keys,
               'أمراض وآفات الأعشاب اللي عندنا كروت ليها، من نفس قاعدة بيانات الموقع.')

# ---------------- organic ----------------
_org = []
for ck, v in agro.items():
    rs = [r for r in v.get('rows', []) if ('عضوي' in r.get('label', '') or 'السماد البلدي' in ' '.join(r.get('items', []))[:200])]
    if rs:
        _org.append((v.get('name') or ck, rs))
_org_rows = ''
for nm, rs in _org[:12]:
    _org_rows += '<tr><th style="width:150px">%s</th><td>%s</td></tr>' % (nm, '<br>'.join(
        '%s: %s' % (r['label'], ' '.join(r.get('items', [])[:2])) for r in rs))
body = ('<section class="sec"><div class="wrap">'
        + stats_strip([(ar_num(len(_org)), 'محصول فيه بيانات تسميد عضوي'), (ar_num(N_ACT), 'مادة فعالة في المكتبة')])
        + '<p class="lead">الزراعة العضوية عندنا معناها: خدمة أرض صح، وتسميد عضوي متحلل، وتدوير مجموعة المادة الفعالة، وعدم الرش من غير تشخيص.</p>'
        + '<table class="tb"><tbody>' + _org_rows + '</tbody></table>'
        + '<div class="note">أي منتج أو شهادة عضوية مش موجودة في بياناتنا مش مكتوبة هنا. الصفحة بتعرض اللي عندنا فعلاً من أدلة الزراعة.</div>'
        + '<p style="margin-top:14px"><a class="btn ghost" href="irac.html">إدارة المقاومة IRAC</a></p>'
        + '</div></section>')
built.append(('organic', page('organic', 'الزراعة العضوية — تسميد وخدمة أرض | اجرو تيك جروب',
                              'التسميد العضوي وخدمة الأرض وتدوير المادة الفعالة من أدلة الزراعة.',
                              'الزراعة العضوية', 'خدمة أرض وتسميد عضوي وتدوير مجموعة.', body)))

# ---------------- smart ----------------
body = ('<section class="sec"><div class="wrap">'
        + stats_strip([(fmt(TOTAL_CARDS), 'كارت في قاعدة البيانات'), (fmt(N_ROWS), 'توصية مبيد'), (ar_num(N_ACT), 'مادة فعالة')])
        + '<p class="lead">الأدوات اللي بنستخدمها في الشغل، وكلها متاحة على الموقع.</p>'
        + '<div class="tools">'
        + '<div class="tool"><h3>حاسبة محلول الرش</h3><p>تحسب كمية المبيد والماء على مساحة الفدان أو عدد اللترات.</p><a href="' + LIVE + 'spray-calculator.html">افتح الحاسبة</a></div>'
        + '<div class="tool"><h3>المشخص</h3><p>تختار المحصول والعرض اللي شايفه وتوصل للأمراض المرشحة بالصور.</p><a href="' + LIVE + 'moshakhis.html">افتح المشخص</a></div>'
        + '<div class="tool"><h3>مكتبة المبيدات</h3><p>' + fmt(N_ROWS) + ' توصية مسجّلة بالجرعة وفترة ما قبل الحصاد.</p><a href="' + LIVE + 'pesticides.html">افتح المكتبة</a></div>'
        + '</div>'
        + '<div class="note">مفيش هنا أي كلام عن ذكاء اصطناعي أو أجهزة مش موجودة. اللي مكتوب هو اللي شغال فعلاً على الموقع.</div>'
        + '</div></section>')
built.append(('smart', page('smart', 'الزراعة الذكية — أدوات الموقع | اجرو تيك جروب',
                            'أدوات الموقع: حاسبة الرش، المشخص، مكتبة المبيدات.',
                            'الزراعة الذكية', 'أدوات بتوفر وقت وتقلل الرش العشوائي.', body)))

print('pages built:', len(built))
for r, n in built:
    print(' ', r, round(n / 1024), 'KB')
print('assets:', len(os.listdir(ASSETS)), 'css', round(len(css) / 1024), 'KB')
