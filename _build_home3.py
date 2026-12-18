# -*- coding: utf-8 -*-
"""Build preview3/home.html from template3's own home section (giant AGROTECH wordmark,
hero, feature cards, page index) with our content and our real numbers."""
import json, os, re, glob, io
from PIL import Image

ROOT = '/downloads/hv2'
BASE = ROOT + '/preview3'
TPL = '/downloads/template3-813a9daa.html'

s = open(TPL, encoding='utf-8').read()
i = s.find('data-page="home"')
i = s.rfind('<section', 0, i)
j = s.find('\n<section class="page"', i)
seg = s[i:j]
seg = re.sub(r'\s*</section>\s*$', '', seg)

# ---------- real numbers from site data ----------
idx = json.load(open(ROOT + '/data/amrad/index.json', encoding='utf-8'))
crops = idx['crops']
n_crops = len(crops)
n_cards = sum(c['n'] for c in crops)
pest = json.load(open(ROOT + '/data/pesticides.json', encoding='utf-8'))
n_pest = len(pest.get('rows', [])) if isinstance(pest, dict) else len(pest)
art = json.load(open(ROOT + '/data/daily-articles.json', encoding='utf-8'))
n_art = len(art.get('articles', art)) if isinstance(art, dict) else len(art)
print('numbers', n_crops, n_cards, n_pest, n_art)

def ar(n):
    return str(n).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))

# ---------- our optimized images ----------
def pick(prefix):
    g = sorted(glob.glob(BASE + '/images/opt/' + prefix + '*.webp'))
    if not g:
        g = sorted(glob.glob(BASE + '/images/opt/amrad-*.webp'))
    p = g[0]
    w, h = 320, 320
    with Image.open(p) as im:
        w, h = im.size
    return ('images/opt/' + os.path.basename(p), w, h)

PICKS = ['amrad-tomato', 'amrad-cotton', 'amrad-citrus', 'amrad-grape', 'amrad-wheat',
         'amrad-maize', 'amrad-potato', 'amrad-onion', 'amrad-pepper', 'amrad-cucumber', 'amrad-mango']
picks = [pick(p) for p in PICKS]

# ---------- replace the 4 invented stats with our real numbers ----------
stats = ('<div class="stats">'
         '<div class="stat"><b dir="ltr">%s</b><span>محصول في الدليل</span></div>'
         '<div class="stat"><b dir="ltr">%s</b><span>كارت مرض وآفة بالصور</span></div>'
         '<div class="stat"><b dir="ltr">%s</b><span>مبيد في قاعدة البيانات</span></div>'
         '<div class="stat"><b dir="ltr">%s</b><span>مقال إرشادي</span></div>'
         '</div>') % (ar(n_crops), ar(n_cards), ar(n_pest), ar(n_art))
seg = re.sub(r'<div class="stats">.*?</div>\s*</div>\s*<div class="mini-cards">',
             stats + '<div class="mini-cards">', seg, count=1, flags=re.S)

# ---------- swap every base64 image for one of ours ----------
it = iter(picks)
def repl_img(m):
    src, w, h = next(it, picks[0])
    return ('<img src="%s" alt="أمراض النبات بالصور" width="%d" height="%d" '
            'loading="lazy" decoding="async">') % (src, w, h)
seg = re.sub(r'<img[^>]*src="data:[^"]*"[^>]*>', repl_img, seg)

# ---------- mini cards: our crops, not template labels ----------
_t = re.findall(r'src="(images/opt/[^"]+)"', open(BASE + '/tomato.html', encoding='utf-8').read())[0]
_t = _t.split('/')[-1]
mini_specs = [('tomato.html', 'أمراض الطماطم', _t.rsplit('-', 0)[0].replace('.webp', '')),
              ('potato.html', 'أمراض البطاطس', 'amrad-potato'),
              ('wheat.html', 'أمراض القمح', 'amrad-wheat'),
              ('cotton.html', 'آفات القطن', 'amrad-cotton')]
mc = '<div class="mini-cards">'
for href, label, pre in mini_specs:
    src, w, h = pick(pre)
    mc += ('<a class="mini-card" href="%s"><span class="mthumb"><img src="%s" alt="%s" width="%d" height="%d" '
           'loading="lazy" decoding="async"></span><span class="mlabel"><span>%s</span></span></a>'
           % (href, src, label, w, h, label))
mc += '</div>'
seg = re.sub(r'<div class="mini-cards">.*?</div>\s*</div>\s*</div>', mc + '</div></div>', seg, count=1, flags=re.S)

# ---------- founder card: brand mark, no invented portrait ----------
seg = re.sub(r'(<div class="founder-card">\s*)<img[^>]*>',
             r'\1<img src="assets/shell-01.jpg" alt="شعار اجروتيك جروب" width="240" height="240" loading="lazy">',
             seg, count=1)

# ---------- relink routes to real .html pages, drop editor hooks ----------
seg = re.sub(r'href="#/([a-z0-9\-]+)"', lambda m: 'href="%s.html"' % m.group(1), seg)
seg = re.sub(r'href="#/home"', 'href="home.html"', seg)
seg = seg.replace(' class="ed"', '').replace(' ed"', '"').replace('class="ed ', 'class="')
seg = seg.replace('class="page active"', 'class="page active home-page"')

# ---------- put it inside the site shell ----------
shell = open(BASE + '/about.html', encoding='utf-8').read()
a = shell.find('<main>') + len('<main>')
b = shell.find('</main>')
out = shell[:a] + '\n' + seg + '\n' + shell[b:]
out = out.replace('<title>من نحن — كريم ربيع | اجرو تيك جروب</title>',
                  '<title>اجرو تيك جروب — أمراض وآفات المحاصيل بالصور والمكافحة</title>')
out = re.sub(r'<meta name="description" content="[^"]*">',
             '<meta name="description" content="%s محصول، %s كارت مرض وآفة بالصور والأعراض والمبيدات، ومقالات إرشادية.">'
             % (ar(n_crops), ar(n_cards)), out, count=1)
open(BASE + '/home.html', 'w', encoding='utf-8').write(out)
print('home KB', round(len(out.encode()) / 1024), 'imgs', len(picks))
