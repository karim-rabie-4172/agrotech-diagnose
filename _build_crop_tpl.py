# -*- coding: utf-8 -*-
"""Crop pages on the template2 crop-page markup + CSS, variant B cards
(.card > .thumb fixed 128px + h3.ed + p.ed, extra photos as a small row in the body).
Same .html filenames as before, so every URL stays unchanged. Nothing is published."""
import re, os, json

ROOT = '/downloads/hv2'
TPL = '/downloads/template2-882133ea.html'
OUT = ROOT + '/preview2/b'
tpl = open(TPL, encoding='utf-8').read()

css = re.findall(r'<style[^>]*>(.*?)</style>', tpl, re.S)[0]
i = tpl.find('id="i-check"')
sprite = tpl[tpl.rfind('<svg', 0, i):tpl.find('</svg>', i) + 6]
header = tpl[tpl.find('<header'):tpl.find('</header>') + 9]
footer = tpl[tpl.find('<footer'):tpl.find('</footer>') + 9]
_tb = tpl.rfind('<div class="topbar">', 0, tpl.find('<header'))
TOPBAR = tpl[_tb:tpl.find('</div></div>', _tb) + 12]
TOPBAR = re.sub(r'<span><svg class="ic"><use href="#i-mail"/></svg>.*?</span>', '', TOPBAR, flags=re.S)
TOPBAR = re.sub(r'<span><svg class="ic"><use href="#i-phone"/></svg>.*?</span>', '', TOPBAR, flags=re.S)
TOPBAR = re.sub(r'<span class="socials">.*?</span>', '', TOPBAR, flags=re.S)
TOPBAR = TOPBAR.replace('حماية النبات • ذكاء المحاصيل', 'تشخيص • مكافحة • إرشاد')

PAGES = [
    ('home', 'الرئيسية'), ('about', 'من نحن'), ('services', 'خدماتنا'),
    ('diseases', 'أمراض النبات'), ('pests', 'مكافحة الآفات'), ('crops', 'دليل المحاصيل'),
    ('formulations', 'المستحضرات'), ('irac', 'إدارة المقاومة IRAC'), ('articles', 'المقالات'),
    ('consultation', 'اطلب استشارة'), ('contact', 'اتصل بنا'),
    ('tomato', 'أمراض الطماطم'), ('potato', 'أمراض البطاطس'), ('wheat', 'أمراض القمح'),
    ('citrus', 'أمراض الموالح'), ('corn', 'الذرة'), ('cotton', 'القطن'), ('cucumber', 'الخيار'),
    ('eggplant', 'الباذنجان'), ('faba', 'الفول البلدي'), ('grapes', 'العنب'), ('mango', 'المانجو'),
    ('onion', 'البصل'), ('pepper', 'الفلفل'), ('rice', 'الأرز'), ('strawberry', 'الفراولة'),
    ('olive', 'الزيتون'), ('nutrition', 'التسميد'), ('irrigation', 'أنظمة الري'), ('seeds', 'البذور والتقاوي'),
    ('banana', 'أمراض الموز'), ('beet', 'بنجر السكر'), ('guava', 'أمراض الجوافة'),
    ('palm', 'النخيل والتمور'), ('pomegranate', 'أمراض الرمان'), ('sugarcane', 'قصب السكر'),
    ('leafy', 'الورقيات'), ('herbs', 'الأعشاب'), ('organic', 'الزراعة العضوية'), ('smart', 'الزراعة الذكية'),
]
ROUTE_NO = {r: n + 1 for n, (r, _) in enumerate(PAGES)}
ROUTE_TITLE = dict(PAGES)

def relink(t):
    for r, _ in PAGES:
        t = t.replace('href="#/%s"' % r, 'href="%s.html"' % r)
    return t.replace('href="#/home"', 'home.html').replace('كل الصفحات (30)', 'كل الصفحات (40)')

header, footer, TOPBAR = relink(header), relink(footer), relink(TOPBAR)

idx = json.load(open(ROOT + '/data/amrad/index.json', encoding='utf-8'))
CROP_AR = {c['key']: c['ar'] for c in idx['crops']}
season = json.load(open(ROOT + '/data/crop-season.json', encoding='utf-8'))
FRAG = {'corn': 'maize', 'grapes': 'grape', 'beet': 'sugarbeet', 'palm': 'datepalm'}

def clean(t):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', t)).strip()

def cards_from(key):
    path = ROOT + '/amrad-crop-%s.html' % FRAG.get(key, key)
    if not os.path.exists(path):
        return []
    f = open(path, encoding='utf-8').read()
    out = []
    for m in re.finditer(r'<article class="am-card"[^>]*data-name="([^"]*)"(.*?)</article>', f, re.S):
        name, body = m.group(1), m.group(2)
        imgs = re.findall(r'<img[^>]+src="([^"]+)"', body)
        ps = [clean(p) for p in re.findall(r'<p[^>]*>(.*?)</p>', body, re.S)]
        ps = [p for p in ps if p and not p.startswith('المصدر') and len(p) > 25]
        d = ps[0] if ps else ''
        d = (d[:150].rsplit(' ', 1)[0] + '…') if len(d) > 150 else d
        out.append({'name': name, 'imgs': imgs, 'desc': d})
    return out

def opt(src):
    stem = os.path.splitext(os.path.basename(src))[0]
    p = OUT + '/images/opt/' + stem + '.webp'
    return ('images/opt/' + stem + '.webp') if os.path.exists(p) else None

def tips_for(key):
    s = season.get(key, {})
    out = []
    for t in s.get('tips', [])[:2]:
        for part in re.split(r'(?<=[.؟])\s+', t):
            part = part.strip()
            if len(part) > 25:
                out.append(part)
            if len(out) >= 4:
                break
        if len(out) >= 4:
            break
    return out[:4]

def doc(route, page_html, title, desc):
    head = tpl[:tpl.find('<style')]
    head = head.replace('<title>اجروتيك جروب | احمِ محصولك.. وازرع بالمعرفة</title>', '<title>%s</title>' % title)
    head = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % desc, head, count=1)
    return head + '<style>' + css + '</style></head><body>' + sprite + TOPBAR + header + page_html + footer + '</body></html>'

EXTRA_STYLE = 'width:31%;height:60px;object-fit:cover;border-radius:8px'

def build(route, keys):
    cards = []
    for k in keys:
        for c in cards_from(k):
            if len(keys) > 1:
                c = dict(c)
                c['desc'] = (CROP_AR.get(k, '') + ' — ' + c['desc'])[:160]
            cards.append(c)
    if not cards:
        print('SKIP (no cards)', route)
        return None
    title_ar = ROUTE_TITLE[route]
    hero = opt(cards[0]['imgs'][0]) if cards[0]['imgs'] else None
    n = ROUTE_NO[route]
    prev_r, prev_t = PAGES[n - 2] if n > 1 else ('home', 'الرئيسية')
    next_r, next_t = PAGES[n] if n < len(PAGES) else ('home', 'الرئيسية')

    body_cards = ''
    for c in cards:
        src = opt(c['imgs'][0]) if c['imgs'] else None
        thumb = ('<div class="thumb"><img src="%s" alt="%s" loading="lazy"></div>' % (src, c['name'])) if src else ''
        extras = [opt(x) for x in c['imgs'][1:4]]
        extras = [x for x in extras if x]
        extra_html = ('<div style="display:flex;gap:4px;margin-top:8px;justify-content:center">' +
                      ''.join('<img src="%s" alt="" loading="lazy" style="%s">' % (x, EXTRA_STYLE) for x in extras) +
                      '</div>') if extras else ''
        body_cards += ('<article class="card">%s<div class="body"><h3 class="ed">%s</h3>'
                       '<p class="ed">%s</p>%s</div></article>') % (thumb, c['name'], c['desc'], extra_html)

    tips = tips_for(keys[0]) if len(keys) == 1 else []
    tips_html = ('<div class="tips"><h3 class="ed">نصائح عملية</h3><ul>' +
                 ''.join('<li><span class="dot"><svg class="ic"><use href="#i-check"/></svg></span>'
                         '<span class="ed">%s</span></li>' % t for t in tips) + '</ul></div>') if tips else ''

    intro = ('%s كارت مرض وآفة على %s بالصور والأعراض وبرنامج المكافحة، من داتا الموقع.'
             % (str(len(cards)).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')), title_ar.replace('أمراض ', '')))
    page = ('<section class="page active" data-page="%s" data-title="%s">' % (route, title_ar) +
            '<div class="phero"><div class="wrap phero-grid"><div>'
            '<span class="badge ed">صفحة %s من ٤٠</span>'
            '<nav class="crumb" aria-label="مسار التنقل"><a href="home.html">الرئيسية</a> ‹ <span>%s</span></nav>'
            '<h1 class="ed">%s</h1><p class="ed">%s</p>'
            '</div><div class="phero-img">%s</div></div></div>'
            % (str(n).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')), title_ar, title_ar, intro,
               ('<img src="%s" alt="%s">' % (hero, title_ar)) if hero else '')) + \
           ('<div class="wrap page-body"><div class="cards">' + body_cards + '</div>' + tips_html +
            '<div class="prevnext">'
            '<a class="pn" href="%s.html">→ الصفحة %s: %s</a>'
            '<a class="pn" href="%s.html">الصفحة %s: %s ←</a></div></div></section>'
            % (prev_r, str(n - 1).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')), prev_t,
               next_r, str(n + 1).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')), next_t))
    return doc(route, page, '%s — %s كارت بالصور | اجروتيك جروب' % (title_ar, str(len(cards)).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))),
               'أمراض وآفات بالصور والأعراض وبرنامج المكافحة من داتا الموقع.')

CROPS = ['tomato', 'potato', 'wheat', 'citrus', 'corn', 'cotton', 'cucumber', 'eggplant', 'faba',
         'grapes', 'mango', 'onion', 'pepper', 'rice', 'strawberry', 'olive', 'banana', 'beet',
         'guava', 'palm', 'pomegranate', 'sugarcane']
GROUPS = {'leafy': ['lettuce', 'spinach', 'chard', 'arugula', 'celery', 'parsley', 'coriander', 'dill'],
          'herbs': [k for k in ['coriander', 'dill', 'parsley', 'cumin', 'anise', 'fennel', 'mint', 'sage'] if k in CROP_AR]}

built = 0
for r in CROPS:
    html = build(r, [r])
    if html:
        open(OUT + '/%s.html' % r, 'w', encoding='utf-8').write(html)
        built += 1
for r, keys in GROUPS.items():
    html = build(r, keys)
    if html:
        open(OUT + '/%s.html' % r, 'w', encoding='utf-8').write(html)
        built += 1
print('crop pages rebuilt on template markup:', built)
