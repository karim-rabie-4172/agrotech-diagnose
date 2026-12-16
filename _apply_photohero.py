# -*- coding: utf-8 -*-
"""هيرو صورة موحّد لكل صفحة (موديل الطماطم).

الاستخدام:
    python3 _apply_photohero.py            # يركّب الهيرو على كل الصفحات
    python3 _apply_photohero.py weeds.html # صفحة واحدة

الصور والارتفاعات في data/hero-images.json — لما توصل صور الأقسام الجديدة
يكفي تعديل الملف ده وتشغيل السكربت تاني (خطوة واحدة على ٦٢٦ صفحة).
"""
import glob, hashlib, io, json, os, re

SKIP_PREFIX = ('preview-', 'index-v2', 'voicetest', 'prev-', '_one', '_rows',
               'crop-', 'ghersa-preview')
SKIP_EXACT = ('index.html', 'offline.html', 'amrad-detail.html', 'about.html', 'sections.html', 'amrad.html', 'library.html')
MAP_PATH = 'data/hero-images.json'

# ---------- شعار AGROTECH المتعبّي بصورة محصول (data/kmark-pages.json) ----------
KMARK_PATH = 'data/kmark-pages.json'
KMARK_CSS = (
    '.ph-hero .kmark{display:table;margin:0 0 14px auto;background:#F4F8EF;border-radius:14px;'
    'padding:11px 20px 14px;box-shadow:0 10px 26px rgba(4,22,13,.32)}'
    '.ph-hero .kmark b{display:block;font-family:\'Rubik\',system-ui,-apple-system,sans-serif;'
    'font-weight:900;line-height:1;letter-spacing:.02em;font-size:clamp(24px,3.2vw,42px);'
    'white-space:nowrap;background-image:url(%s);background-size:cover;background-position:center 50%%;'
    'background-repeat:no-repeat;background-clip:text;-webkit-background-clip:text;color:transparent;'
    '-webkit-text-fill-color:transparent;padding-inline-end:.02em}'
    '@media(max-width:600px){.ph-hero .kmark{margin:0 0 11px auto;padding:9px 13px 11px;border-radius:11px}'
    '.ph-hero .kmark b{font-size:8.6vw;letter-spacing:.01em;padding-inline-end:.01em}}'
)


def load_kmark():
    """بيرجّع (مجموعة الصفحات, مسار صورة التعبئة)."""
    try:
        d = json.load(io.open(KMARK_PATH, encoding='utf-8'))
    except Exception:
        return set(), None
    return set(d.get('pages') or []), d.get('photo')


def kmark_html(pages, photo, f):
    if f not in pages or not photo:
        return ''
    return ('<style>' + KMARK_CSS % photo + '</style>'
            '<div class="kmark" role="img" aria-label="AGROTECH"><b>AGROTECH</b></div>')


DEFAULTS = {
    "weeds": {"label": "الحشائش", "height": 330,
              "images": ["images/weeds/crabgrass.jpg", "images/weeds/bermudagrass.jpg",
                         "images/weeds/bindweed.jpg", "images/weeds/canarygrass.jpg",
                         "images/weeds/darnel.jpg", "images/weeds/dock.jpg"]},
    "amrad": {"label": "الأمراض والآفات", "height": 330,
              "images": ["images/home/sec-amrad.webp", "images/amrad/001-almond-1-kiwi-anthracnose-fruit.webp",
                         "images/amrad/002-kiwi-5-kiwi-soft-rot-01.webp", "images/amrad/003-kiwi-5-kiwi-soft-rot-02.webp",
                         "images/disease-crops/almond-alternaria-leaf-spot.jpg"]},
    "pests": {"label": "الآفات والحشرات", "height": 330,
              "images": ["images/home/sec-insects.webp", "images/pests/cpb.jpg", "images/pests/cornborer.jpg",
                         "images/pests/beanweevil.jpg", "images/pests/cmv.jpg"]},
    "deficiency": {"label": "نقص العناصر", "height": 320, "images": ["images/home/sec-deficiency.webp"]},
    # صور الأقسام الخمس (ويكيميديا كومونز، كريدتها في فوتر كل صفحة)
    "products": {"label": "المستحضرات", "height": 340, "pos": "72% 50%",
                 "images": ["images/heroes-sec/products.webp"]},
    "library": {"label": "المكتبة", "height": 340, "pos": "50% 50%",
                "images": ["images/heroes-sec/articles.webp"]},
    "search": {"label": "البحث", "height": 330, "pos": "50% 50%",
               "images": ["images/heroes-sec/search.webp"]},
    "articles": {"label": "المقالات", "height": 330, "pos": "68% 50%",
                 "images": ["images/heroes-sec/articles.webp"]},
    "about": {"label": "عن أجروتك", "height": 340, "pos": "58% 50%",
              "images": ["images/heroes-sec/about.webp"]},
    "field": {"label": "أجروتك", "height": 330,
              "images": ["images/hero-home.webp", "images/hero-home2.webp",
                         "images/heroes/berseem.jpg", "images/heroes/wheat.jpg", "images/heroes/maize.jpg"]},
}

RULES = [
    ('weeds', ('weeds', 'weed-')),
    ('amrad', ('amrad', 'disease', 'diseas')),
    ('pests', ('pest', 'insect', 'enem', 'worm')),
    ('deficiency', ('deficien',)),
    ('products', ('product', 'active', 'group', 'frac', 'spray')),
    ('library', ('librar', 'book', 'lib-', 'pdf')),
    ('search', ('search', 'q-')),
    ('articles', ('article', 'today', 'news')),
    ('about', ('about', 'contact', 'team')),
    ('field', ()),
]


def load_map():
    m = json.loads(json.dumps(DEFAULTS))
    if os.path.exists(MAP_PATH):
        try:
            user = json.load(io.open(MAP_PATH, encoding='utf-8'))
        except Exception:
            user = {}
        for k, v in user.items():
            if isinstance(v, dict):
                m.setdefault(k, {}).update(v)
    return m


MAP = load_map()


def section_of(f):
    for key, prefixes in RULES:
        if any(f.startswith(p) for p in prefixes):
            return key
    return 'field'


def pick_image(f, img=None):
    """صورة الهيرو: صريحة لو اتبعتت، وإلا من القسم بتوزيع ثابت على الصفحة."""
    if img:
        return img
    key = section_of(f)
    spec = MAP[key]
    pool = spec.get('images') or MAP['field']['images']
    h = int(hashlib.md5(f.encode('utf-8')).hexdigest(), 16)
    return pool[h % len(pool)]


def apply_hero(f, s, img=None, height=None):
    """يركّب هيرو صورة على نص الصفحة ويرجّع (النص الجديد, الحالة)."""
    if '<html' not in s.lower():
        return s, 'fragment'
    if 'class="ph-hero gh-hero"' in s or 'class="gh-hero"' in s:
        # هيرو جرافيك موحّد (data/ghero.json) — بنسيبه زي ما هو
        return s, 'graphic'
    if 'class="ph-hero"' in s:
        return refresh_hero(f, s, img=img, height=height)
    m = re.search(r'</header>\s*</div>', s)
    if not m:
        return s, 'no-shell'
    key = section_of(f)
    label = MAP[key].get('label', 'أجروتك')
    hgt = height or MAP[key].get('height', 330)
    image = pick_image(f, img)
    h1, lead = title_parts(s)
    if '<h1' not in h1:
        return s, 'no-title'
    # نشيل الشرايط القديمة والعنوان اللي اتنقل
    s = re.sub(r'<section class="phero-band">[\s\S]*?</section>\s*', '', s, count=1)
    s = re.sub(r'<div class="page-hero">[\s\S]*?</div>\s*</div>\s*', '', s, count=1)
    mm = re.search(r'<h1[^>]*>[\s\S]*?</h1>\s*(<p[^>]*>[\s\S]*?</p>\s*)?', s)
    if mm:
        s = s[:mm.start()] + s[mm.end():]
    day, s = cut_block(s, 'class="hd-dayblk"')
    m = re.search(r'</header>\s*</div>', s)
    if not m:
        return s, 'no-shell2'
    top = hero_html(label, image, hgt, h1, lead, MAP[key].get('pos', 'center')) + ('\n' + day + '\n' if day else '')
    kpages, kphoto = load_kmark()
    km = kmark_html(kpages, kphoto, f)
    if km:
        top = top.replace('<div class="pw">', '<div class="pw">' + km, 1)
    out = s[:m.end()] + '\n' + top + s[m.end():]
    # الهيدر يبقى شفاف فوق الصورة: كلاس على الهيدر نفسه (أقوى من ستايل الصفحة)
    out = re.sub(r'<header class="([^"]*)"',
                 lambda x: '<header class="%s"' % (x.group(1) + ' hd-trans' if 'hd-trans' not in x.group(1) else x.group(1)),
                 out, count=1)
    out = re.sub(r'<body\b([^>]*?)class="([^"]*)"',
                 lambda x: '<body%sclass="%s"' % (x.group(1), ' '.join(sorted(set(
                     [c for c in x.group(2).split() if c not in ('hd-dark',)] + ['hd-clear', 'hd-hero'])))), out, count=1)
    return out, 'ok'


def refresh_hero(f, s, img=None, height=None):
    """يحدّث هيرو موجود بالصورة/الارتفاع الجديد من غير ما يلمس العنوان."""
    orig = s
    # شيل أي شريط هيرو قديم فاضل (page-hero / phero-band) قبل التحديث
    for marker in ('class="page-hero', 'class="phero-band"'):
        blk, rest = cut_block(s, marker)
        if blk:
            s = rest
    m = re.search(r'<section class="ph-hero"[\s\S]*?</section>', s)
    if not m:
        return s, 'already'
    key = section_of(f)
    label = MAP[key].get('label', 'أجروتك')
    hgt = height or MAP[key].get('height', 330)
    pos = MAP[key].get('pos', 'center')
    image = pick_image(f, img)
    h1 = re.search(r'<h1[\s\S]*?</h1>', m.group(0))
    lead = re.search(r'<p class="ph-lead">([\s\S]*?)</p>', m.group(0))
    if not h1:
        return s, 'no-title'
    new = hero_html(label, image, hgt, h1.group(0), lead.group(1) if lead else '', pos)
    kpages, kphoto = load_kmark()
    km = kmark_html(kpages, kphoto, f)
    if km:
        new = new.replace('<div class="pw">', '<div class="pw">' + km, 1)
    out = s[:m.start()] + new.rstrip('\n') + s[m.end():]
    out = re.sub(r'<header class="([^"]*)"',
                 lambda x: '<header class="%s"' % (x.group(1) if 'hd-trans' in x.group(1) else x.group(1) + ' hd-trans'),
                 out, count=1)
    out = re.sub(r'<body\b([^>]*?)class="([^"]*)"',
                 lambda x: '<body%sclass="%s"' % (x.group(1), ' '.join(sorted(set(
                     [c for c in x.group(2).split() if c not in ('hd-dark',)] + ['hd-clear', 'hd-hero'])))), out, count=1)
    # بانر ثابت مكتوب بإيد فوق الهيرو (library.html) — ننقله تحت الهيرو
    mb = re.search(r'(<body[^>]*>)\s*(<div style="max-width:900px;margin:12px auto 0[\s\S]*?</div>)\s*', out)
    if mb:
        banner = mb.group(2)
        out = out[:mb.start(2)] + out[mb.end(2):]
        mh = re.search(r'<section class="ph-hero"[\s\S]*?</section>', out)
        if mh:
            out = out[:mh.end()] + '\n' + banner + out[mh.end():]
    return out, ('refreshed' if (out != s or s != orig) else 'already')


def hero_html(label, image, height, h1, lead, pos='center'):
    ld = '<p class="ph-lead">%s</p>' % lead if lead else ''
    return ('<section class="ph-hero" style="--ph-h:%dpx;background-position:%s;background-image:'
            'linear-gradient(180deg,rgba(4,22,13,.58),rgba(4,22,13,.76)),url(%s)">'
            '<div class="pw"><p class="ph-kick">%s</p>%s%s</div></section>\n'
            % (height, pos, image, label, h1, ld))


def cut_block(s, marker):
    i = s.find(marker)
    if i < 0:
        return '', s
    j = s.rfind('<', 0, i)
    m = re.match(r'<(div|details|section|nav)\b', s[j:])
    if not m:
        return '', s
    name = m.group(1)
    depth, end = 0, None
    for t in re.finditer(r'<%s\b|</%s>' % (name, name), s[j:]):
        if t.group(0).startswith('</'):
            depth -= 1
            if depth == 0:
                end = j + t.end()
                break
        else:
            depth += 1
    if not end:
        return '', s
    return s[j:end], s[:j] + s[end:]


def title_parts(s):
    m = re.search(r'<section class="phero-band">([\s\S]*?)</section>', s)
    if m:
        inner = m.group(1)
        h1 = re.search(r'<h1[^>]*>[\s\S]*?</h1>', inner)
        lead = re.search(r'<p[^>]*>([\s\S]*?)</p>', inner)
        if h1:
            return h1.group(0), (lead.group(1) if lead else '')
    m = re.search(r'<h1[^>]*>([\s\S]*?)</h1>', s)
    if m:
        lead = ''
        mm = re.match(r'\s*<p[^>]*>([\s\S]*?)</p>', s[m.end():m.end() + 600])
        if mm:
            lead = mm.group(1)
        return m.group(0), lead
    t = re.search(r'<title>([^<]*)</title>', s)
    return '<h1>%s</h1>' % (t.group(1).split('—')[0].strip() if t else ''), ''


def main(files=None):
    stat = {}
    for f in (files or sorted(glob.glob('*.html'))):
        if not files and (f.startswith(SKIP_PREFIX) or f in SKIP_EXACT):
            continue
        s = io.open(f, encoding='utf-8').read()
        out, why = apply_hero(f, s)
        stat[why] = stat.get(why, 0) + 1
        if why in ('ok', 'refreshed') and out != s:
            io.open(f, 'w', encoding='utf-8').write(out)
    print(stat)


if __name__ == '__main__':
    import sys
    main(sys.argv[1:] or None)
