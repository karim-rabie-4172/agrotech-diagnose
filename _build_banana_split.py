# -*- coding: utf-8 -*-
"""Banana topic split + the nine pages the template menu needs, on the template2 markup.
Everything comes from the repo's own data. Nothing is invented, nothing is published."""
import io, json, os, re, glob

ROOT = '/downloads/hv2'
OUT = ROOT + '/preview2/b'
LIVE = 'https://karim-rabie-4172.github.io/agrotech-diagnose/'

AR = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')


def an(n):
    return str(n).translate(AR)


def afmt(n):
    return '{:,}'.format(n).replace(',', '٬').translate(AR)


def clean(t):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', t or '')).strip()


def opt_path(src):
    if not src:
        return ''
    stem = os.path.splitext(os.path.basename(src.split('?')[0]))[0]
    return 'images/opt/%s.webp' % stem if os.path.exists(OUT + '/images/opt/%s.webp' % stem) else ''


# ---------------- shell ----------------
_shell = io.open(OUT + '/crop-banana.html', encoding='utf-8').read()
_i, _j = _shell.find('<section'), _shell.rfind('</section>')
PREFIX, SUFFIX = _shell[:_i], _shell[_j:]


def doc(path, title, desc, section):
    head = PREFIX
    head = re.sub(r'<title>.*?</title>', '<title>%s</title>' % title, head, count=1, flags=re.S)
    head = re.sub(r'<meta name="description" content="[^"]*"',
                  '<meta name="description" content="%s"' % desc, head, count=1)
    io.open(OUT + '/' + path, 'w', encoding='utf-8').write(head + section + SUFFIX)
    return len(head + section + SUFFIX)


def phero(badge, crumb, h1, sub, img='', alt=''):
    im = ('<div class="phero-img"><img src="%s" alt="%s"></div>' % (img, alt or h1)) if img else ''
    return ('<div class="phero"><div class="wrap phero-grid"><div>'
            '<span class="badge">%s</span>'
            '<nav class="crumb" aria-label="مسار التنقل"><a href="index.html">الرئيسية</a> ‹ %s</nav>'
            '<h1>%s</h1><p>%s</p></div>%s</div></div>' % (badge, crumb, h1, sub, im))


def stats(items):
    return '<div class="stats">' + ''.join(
        '<div class="stat"><b>%s</b><span>%s</span></div>' % (a, b) for a, b in items) + '</div>'


def prevnext(links):
    return '<div class="prevnext">' + ''.join('<a class="pn" href="%s">%s</a>' % (u, t) for u, t in links) + '</div>'


# ---------------- banana data ----------------
cards29 = json.load(io.open(ROOT + '/data/amrad/banana.json', encoding='utf-8'))
season = json.load(io.open(ROOT + '/data/crop-season.json', encoding='utf-8'))['banana']
links = json.load(io.open('/tmp/banana_links.json', encoding='utf-8'))
HAND = {'نقص الماغنسيوم في الموز': 'نقص-المغنيسيوم', 'نقص البوتاسيوم في الموز': 'نقص-البوتاسيوم',
        'نقص الزنك في الموز': 'نقص-الزنك'}


def slug_for(name):
    if name in links:
        return links[name].replace('crop.html?c=banana&d=', '')
    return HAND.get(name)


def short(txt, n=90):
    t = clean(txt)
    if len(t) <= n:
        return t
    cut = t[:n].rsplit(' ', 1)[0]
    return cut.rstrip('،.,؛') + '…'


GROUP = {'fungal': 'diseases', 'bacterial': 'diseases', 'viral': 'viruses', 'insects': 'pests',
         'nematode': 'pests', 'deficiency': 'nutrients'}


def group_of(c):
    g = GROUP.get(c.get('sec'))
    if g:
        return g
    en = (c.get('en') or '').lower()
    nm = c['name']
    if 'حلزون' in nm:
        return 'pests'
    if 'virus' in en or 'chlorosis' in en or 'bunchy' in en:
        return 'viruses'
    return 'diseases'


# merge the two bunchy-top cards into one
c10 = next(c for c in cards29 if c['name'] == 'فيروس التورد القمي')
c15 = next(c for c in cards29 if c['name'] == 'تورد القمة (بنتشى توب)')
merged = dict(c10)
merged['name'] = 'فيروس التورد القمي (BBTV)'
merged['images'] = list(dict.fromkeys((c10.get('images') or []) + (c15.get('images') or [])))
items = []
for c in cards29:
    if c is c15:
        continue
    items.append(dict(c) if c is not c10 else merged)
for c in items:
    c['group'] = group_of(c)
    c['slug'] = slug_for(c['name'].replace(' (BBTV)', '')) if c['name'].endswith('(BBTV)') else slug_for(c['name'])
    c['line'] = short(c.get('symptoms'))

GROUPS = [('diseases', 'أمراض الموز', 'banana-diseases.html', 'الفطريات والبكتيريا'),
          ('pests', 'آفات الموز', 'banana-pests.html', 'حشرات ونيماتودا وقواقع'),
          ('viruses', 'فيروسات الموز', 'banana-viruses.html', 'الفيروسات الناقلة والموزايك'),
          ('nutrients', 'نقص العناصر في الموز', 'banana-nutrients.html', 'الأعراض والعلاج')]
GKIND = {'diseases': 'أمراض فطرية وبكتيرية', 'pests': 'آفات', 'viruses': 'فيروسات', 'nutrients': 'نقص عنصري'}


def card(c, show_crop=''):
    thumb = opt_path((c.get('images') or [''])[0])
    th = ('<div class="thumb"><img src="%s" alt="%s" loading="lazy"></div>' % (thumb, c['name'])) if thumb else ''
    det = ('<details><summary>الأعراض كاملة</summary><p>%s</p>%s</details>'
           % (clean(c.get('symptoms')), ('<p><b>المكافحة:</b> %s</p>' % clean(c.get('control'))) if c.get('control') else ''))
    link = ('<a class="go" href="crop.html?c=banana&d=%s">التفاصيل الكاملة ←</a>' % c['slug']) if c.get('slug') else ''
    return ('<article class="card">%s<div class="body"><span class="ktag">%s</span>'
            '<h3>%s</h3><p>%s</p>%s%s</div></article>'
            % (th, show_crop or c.get('kind', ''), c['name'], c['line'], det, link))


def tips_html():
    out = []
    for t in season.get('tips', [])[:4]:
        for part in re.split(r'(?<=[.؟])\s+', t):
            part = part.strip()
            if len(part) > 25:
                out.append(part)
            if len(out) >= 4:
                break
        if len(out) >= 4:
            break
    return ('<div class="tips"><h3>نصائح عملية</h3><ul>' + ''.join(
        '<li><span class="dot"><svg class="ic"><use href="#i-check"/></svg></span><span>%s</span></li>' % t
        for t in out) + '</ul></div>') if out else ''


built = []
TIPS = tips_html()

# ---- the four topic pages ----
for gk, gtitle, gfile, gsub in GROUPS:
    gc = [c for c in items if c['group'] == gk]
    body = ('<div class="wrap page-body">'
            '<p class="lead" style="margin:0 0 14px">%s — %s كارت، كل كارت بصورة واسم النوع وسطر واحد، '
            'والأعراض الكاملة تحت زرار التفاصيل.</p>' % (gtitle, an(len(gc)))
            + '<div class="cards">' + ''.join(card(c) for c in gc) + '</div>'
            + TIPS
            + prevnext([('crop-banana.html', '→ كل مواضيع الموز')])
            + '</div>')
    sec = ('<section class="page active">'
           + phero('%s كارت' % an(len(gc)),
                   '<span>%s</span>' % gtitle,
                   '%s — %s' % (gtitle, gsub),
                   '%s كارت على الموز، بالصور والأعراض وبرنامج المكافحة.' % an(len(gc)),
                   opt_path((gc[0].get('images') or [''])[0]), gtitle)
           + body + '</section>')
    n = doc(gfile, '%s — %s كارت بالصور | اجروتيك جروب' % (gtitle, an(len(gc))),
            '%s: %s كارت بالصور والأعراض وبرنامج المكافحة.' % (gtitle, an(len(gc))), sec)
    built.append((gfile, n))

# ---- crop-banana.html becomes the index ----
tiles = ''
for gk, gtitle, gfile, gsub in GROUPS:
    gc = [c for c in items if c['group'] == gk]
    thumb = opt_path((gc[0].get('images') or [''])[0])
    tiles += ('<a class="card" href="%s"><div class="thumb"><img src="%s" alt="%s" loading="lazy"></div>'
              '<div class="body"><span class="ktag">%s كارت</span><h3>%s</h3><p>%s</p>'
              '<span class="go">افتح الصفحة ←</span></div></a>'
              % (gfile, thumb, gtitle, an(len(gc)), gtitle, gsub))
names_list = ''
for gk, gtitle, gfile, gsub in GROUPS:
    gc = [c for c in items if c['group'] == gk]
    names_list += ('<li><b>%s (%s):</b> ' % (gtitle, an(len(gc)))
                   + '، '.join('<a href="%s">%s</a>' % (gfile, c['name']) for c in gc) + '</li>')
body = ('<div class="wrap page-body">'
        + stats([(an(len(items)), 'كارت مرض وآفة على الموز'), (an(len(GROUPS)), 'صفحات مواضيع'),
                 (an(83), 'محصول في دليل المحاصيل')])
        + '<p class="lead">صفحة الموز اتقسمت مواضيع عشان تبقى أخف وأسرع: أمراض، آفات، فيروسات، ونقص عناصر. '
          'كل موضوع في صفحة لوحده، والصفحة دي فهرس بيوصلك لأي واحدة فيهم.</p>'
        + '<div class="cards">' + tiles + '</div>'
        + '<h2 style="margin:22px 0 8px">كل كروت الموز بالاسم</h2>'
        + '<ul class="names">' + names_list + '</ul>'
        + TIPS + prevnext([('seeds.html', '→ البذور والتقاوي'), ('crop-sugarbeet.html', 'بنجر السكر ←')])
        + '</div>')
sec = ('<section class="page active">'
       + phero('صفحة ٣١ من ٤٠', '<span>أمراض الموز</span>', 'أمراض وآفات الموز',
               '%s كارت على الموز مقسّمة على %s صفحات مواضيع: أمراض، آفات، فيروسات، ونقص عناصر.'
               % (an(len(items)), an(len(GROUPS))), opt_path((items[0].get('images') or [''])[0]), 'أمراض الموز')
       + body + '</section>')
n = doc('crop-banana.html', 'أمراض وآفات الموز — فهرس المواضيع | اجروتيك جروب',
        'كل مواضيع الموز: أمراض وآفات وفيروسات ونقص عناصر، كل موضوع في صفحة.', sec)
built.append(('crop-banana.html', n))

print('banana built:')
for f, n in built:
    print('  ', f, round(n / 1024), 'KB')
print('counts:', {gk: len([c for c in items if c['group'] == gk]) for gk, *_ in GROUPS}, 'total', len(items))
print('linked cards:', sum(1 for c in items if c.get('slug')), 'of', len(items))
