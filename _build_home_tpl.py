# -*- coding: utf-8 -*-
"""Home page rebuilt verbatim on template2's home markup + CSS:
his .hero two-column (copy + .hero-photo), .trust, .main-sec, .cards, .pages-index.
Only content swapped: our real numbers, his own photos extracted to real files, 40-page index."""
import re, os, io, base64, json
from PIL import Image

ROOT = '/downloads/hv2'
TPL = '/downloads/template2-882133ea.html'
OUT = ROOT + '/preview2/b'
IMGDIR = OUT + '/images/tpl'
os.makedirs(IMGDIR, exist_ok=True)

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

def relink(t):
    for r, _ in PAGES:
        t = t.replace('href="#/%s"' % r, 'href="%s.html"' % r)
    t = t.replace('href="#/home"', 'home.html')
    return t.replace('كل الصفحات (30)', 'كل الصفحات (40)')

def _no_ed(t):
    return re.sub(r'class="([^"]*)"', lambda m: ('class="%s"' % ' '.join(c for c in m.group(1).split() if c != 'ed')) if any(c != 'ed' for c in m.group(1).split()) else '', t)
header, footer, TOPBAR = _no_ed(relink(header)), _no_ed(relink(footer)), _no_ed(relink(TOPBAR))

# ---------- template home section, verbatim ----------
i = tpl.find('data-page="home"')
start = tpl.rfind('<section', 0, i)
end = tpl.find('\n<section class="page"', i)
seg = tpl[start:end]
seg = re.sub(r'\s*</section>\s*$', '', seg)

# ---------- his photos: base64 -> real optimised files ----------
SIZES = [(1600, 900), (700, 900), (420, 420), (420, 420), (420, 420), (420, 420), (420, 420), (420, 420), (420, 420)]
counter = {'n': 0}
def repl_img(m):
    n = counter['n']
    counter['n'] += 1
    b64 = m.group(2)
    raw = base64.b64decode(b64)
    im = Image.open(io.BytesIO(raw)).convert('RGB')
    maxw, maxh = SIZES[n] if n < len(SIZES) else (420, 420)
    w, h = im.size
    scale = min(1.0, maxw / w, maxh / h)
    if scale < 1:
        im = im.resize((int(w * scale), int(h * scale)), Image.LANCZOS)
    name = 'home-%d.webp' % (n + 1)
    im.save(IMGDIR + '/' + name, 'WEBP', quality=78, method=4)
    attrs = re.sub(r'src="data:[^"]*"', 'src="images/tpl/%s"' % name, m.group(0))
    attrs = attrs.replace('src="images/tpl/%s"' % name, 'src="images/tpl/%s" width="%d" height="%d"' % (name, im.size[0], im.size[1]))
    if n > 0 and 'loading=' not in attrs:
        attrs = attrs.replace('<img', '<img loading="lazy" decoding="async"', 1)
    return attrs
seg = re.sub(r'<img[^>]+src="data:image/([a-z]+);base64,([^"]+)"[^>]*>', repl_img, seg)
print('photos extracted', counter['n'])

# ---------- our real numbers in his stats ----------
idx = json.load(open(ROOT + '/data/amrad/index.json', encoding='utf-8'))
n_cards = sum(c['n'] for c in idx['crops'])
n_crops = len(idx['crops'])
pest = json.load(open(ROOT + '/data/pesticides.json', encoding='utf-8'))
n_rows = len(pest['rows'])
act = {r[1].strip() for r in pest['rows'] if isinstance(r, list) and len(r) > 1 and r[1]}
def ar(n):
    return str(n).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))
stats = ('<div class="stats">'
         '<div class="stat"><svg class="ic"><use href="#i-shield"/></svg><b>%s</b><span>كارت مرض وآفة</span></div>'
         '<div class="stat"><svg class="ic"><use href="#i-chart"/></svg><b>%s</b><span>محصول مغطى</span></div>'
         '<div class="stat"><svg class="ic"><use href="#i-flask"/></svg><b>%s</b><span>توصية مبيد مسجّلة</span></div>'
         '<div class="stat"><svg class="ic"><use href="#i-users"/></svg><b>%s</b><span>صفحة</span></div>'
         '</div>') % (ar(n_cards), ar(n_crops), ar(n_rows), ar(len(PAGES)))
seg = re.sub(r'<div class="stats">.*?</div>\s*</div>\s*<div class="hero-photo">', stats + '</div><div class="hero-photo">', seg, count=1, flags=re.S)

# ---------- glass card: real number, his markup ----------
seg = seg.replace('<b class="ed">محاصيل أصحّ</b><span class="ed">زراعة مستدامة</span>',
                  '<b>%s كارت</b><span>مرض وآفة بالصور</span>' % ar(n_cards))
seg = seg.replace('<b class="ed">محاصيل أصحّ</b><span class="ed">زراعة مستدامة</span>',
                  '<b>%s كارت</b><span>مرض وآفة بالصور</span>' % ar(n_cards))

# ---------- founder card: a real field/crop photo for now (his own portrait is pending) ----------
src_photo = None
for cand in ('amrad-ref-tomato-24-1', 'amrad-ref-wheat-124-1', 'amrad-g1-potato01'):
    p2 = OUT + '/images/opt/' + cand + '.webp'
    if os.path.exists(p2):
        src_photo = 'images/opt/' + cand + '.webp'
        break
if src_photo:
    seg = re.sub(r'(<div class="founder-card">\s*)<img[^>]*>',
                 r'\1<img src="%s" alt="حقل محصول — صورة من أرشيف الموقع" loading="lazy">' % src_photo,
                 seg, count=1)

# ---------- seventh card, same markup as his six ----------
new_card = ('<article class="card"><div class="thumb"><img src="%s" alt="تسميد وري المحاصيل" loading="lazy">'
            '<span class="cic"><svg class="ic"><use href="#i-sprout"/></svg></span></div>'
            '<div class="body"><h3>التغذية والتسميد</h3>'
            '<p>برامج التسميد والري لكل محصول من أدلة الزراعة.</p>'
            '<a class="go" href="nutrition.html">تصفح الآن ←</a></div></article>') % (src_photo or 'images/tpl/home-3.webp')
arts = list(re.finditer(r'<article class="card">.*?</article>', seg, re.S))
if len(arts) >= 6:
    last = arts[5]
    seg = seg[:last.end()] + new_card + seg[last.end():]
    print('cards now', len(list(re.finditer(r'<article class="card">', seg))))

# ---------- 40-page index in his .pgrid ----------
pg = ''.join('<a%s href="%s.html"><b>%s</b><span>%s</span></a>' % (' class="active"' if r == 'home' else '', r, ar(k + 1), t)
             for k, (r, t) in enumerate(PAGES))
seg = re.sub(r'<div class="pgrid">.*?</div>', '<div class="pgrid">' + pg + '</div>', seg, count=1, flags=re.S)
seg = seg.replace('تصفح كل صفحات الموقع — 30 صفحة', 'تصفح كل صفحات الموقع — ٤٠ صفحة')

# ---------- editor hooks out, routes in ----------
seg = relink(seg)
def _drop_ed(m):
    cls = [c for c in m.group(1).split() if c != 'ed']
    return ('class="%s"' % ' '.join(cls)) if cls else ''
seg = re.sub(r'class="([^"]*)"', _drop_ed, seg)

head = tpl[:tpl.find('<style')]
head = head.replace('<title>اجروتيك جروب | احمِ محصولك.. وازرع بالمعرفة</title>',
                    '<title>اجروتيك جروب — أمراض وآفات المحاصيل بالصور والمكافحة</title>')
head = re.sub(r'<meta name="description" content="[^"]*">',
              '<meta name="description" content="%s محصول، %s كارت مرض وآفة بالصور والأعراض، و%s توصية مبيد مسجّلة.">'
              % (ar(n_crops), ar(n_cards), ar(n_rows)), head, count=1)

doc = head + '<style>' + css + '</style></head><body>' + sprite + TOPBAR + header + seg + footer + '</body></html>'
open(OUT + '/home.html', 'w', encoding='utf-8').write(doc)
print('home KB', round(len(doc.encode()) / 1024))
