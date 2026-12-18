# -*- coding: utf-8 -*-
"""Banana stays ONE page, light: 28 cards (the two bunchy-top cards merged into one
with all five photos), one line of text each, full symptoms folded under a toggle,
and cards past the first 12 folded behind 'اعرض باقي الكروت'."""
import io, json, os, re

ROOT = '/downloads/hv2'
OUT = ROOT + '/preview2/b'
AR = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')


def an(n):
    return str(n).translate(AR)


def clean(t):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', t or '')).strip()


def short(txt, n=90):
    t = clean(txt)
    return t if len(t) <= n else t[:n].rsplit(' ', 1)[0].rstrip('،.,؛') + '…'


def opt_path(src):
    if not src:
        return ''
    stem = os.path.splitext(os.path.basename(src.split('?')[0]))[0]
    return 'images/opt/%s.webp' % stem if os.path.exists(OUT + '/images/opt/%s.webp' % stem) else ''


_shell = io.open('/tmp/crop-banana.before.html', encoding='utf-8').read()
_i, _j = _shell.find('<section'), _shell.rfind('</section>')
PREFIX, SUFFIX = _shell[:_i], _shell[_j:]

cards29 = json.load(io.open(ROOT + '/data/amrad/banana.json', encoding='utf-8'))
season = json.load(io.open(ROOT + '/data/crop-season.json', encoding='utf-8'))['banana']
links = json.load(io.open('/tmp/banana_links.json', encoding='utf-8'))
HAND = {'نقص الماغنسيوم في الموز': 'نقص-المغنيسيوم', 'نقص البوتاسيوم في الموز': 'نقص-البوتاسيوم',
        'نقص الزنك في الموز': 'نقص-الزنك'}


def slug_for(name):
    if name in links:
        return links[name].replace('crop.html?c=banana&d=', '')
    return HAND.get(name)


c10 = next(c for c in cards29 if c['name'] == 'فيروس التورد القمي')
c15 = next(c for c in cards29 if c['name'] == 'تورد القمة (بنتشى توب)')
merged = dict(c10)
merged['name'] = 'فيروس التورد القمي (BBTV)'
merged['images'] = list(dict.fromkeys((c10.get('images') or []) + (c15.get('images') or [])))

items = [merged if c is c10 else dict(c) for c in cards29 if c is not c15]
ORDER = ['fungal', 'bacterial', 'viral', 'insects', 'nematode', 'deficiency', 'other']
items.sort(key=lambda c: ORDER.index(c.get('sec')) if c.get('sec') in ORDER else 99)


def card(c):
    thumb = opt_path((c.get('images') or [''])[0])
    th = ('<div class="thumb"><img src="%s" alt="%s" loading="lazy"></div>' % (thumb, c['name'])) if thumb else ''
    det = ('<details><summary>الأعراض كاملة</summary><p>%s</p>%s</details>'
           % (clean(c.get('symptoms')), ('<p><b>المكافحة:</b> %s</p>' % clean(c.get('control'))) if c.get('control') else ''))
    slug = slug_for(c['name'].replace(' (BBTV)', '')) if c['name'].endswith('(BBTV)') else slug_for(c['name'])
    link = ('<a class="go" href="crop.html?c=banana&d=%s">التفاصيل الكاملة ←</a>' % slug) if slug else ''
    return ('<article class="card">%s<div class="body"><span class="ktag">%s</span>'
            '<h3 class="ed">%s</h3><p class="ed">%s</p>%s%s</div></article>'
            % (th, c.get('kind', ''), c['name'], short(c.get('symptoms')), det, link))


html_cards = [card(c) for c in items]
VIS = 12
if len(html_cards) > VIS:
    grid = ('<div class="cards">' + ''.join(html_cards[:VIS]) + '</div>'
            '<details class="more"><summary>اعرض باقي الكروت (%s)</summary><div class="cards">'
            % an(len(html_cards) - VIS) + ''.join(html_cards[VIS:]) + '</div></details>')
else:
    grid = '<div class="cards">' + ''.join(html_cards) + '</div>'

tips = []
for t in season.get('tips', [])[:4]:
    for part in re.split(r'(?<=[.؟])\s+', t):
        part = part.strip()
        if len(part) > 25:
            tips.append(part)
        if len(tips) >= 4:
            break
    if len(tips) >= 4:
        break
tips_html = ('<div class="tips"><h3>نصائح عملية</h3><ul>' + ''.join(
    '<li><span class="dot"><svg class="ic"><use href="#i-check"/></svg></span><span>%s</span></li>' % t
    for t in tips) + '</ul></div>') if tips else ''

section = ('<section class="page active" data-page="banana" data-title="أمراض الموز">'
           '<div class="phero"><div class="wrap phero-grid"><div>'
           '<span class="badge">صفحة ٣١ من ٤٠</span>'
           '<nav class="crumb" aria-label="مسار التنقل"><a href="index.html">الرئيسية</a> ‹ <span>أمراض الموز</span></nav>'
           '<h1>أمراض وآفات الموز</h1>'
           '<p>%s كارت مرض وآفة على الموز: أمراض فطرية وبكتيرية، آفات، فيروسات، ونقص عناصر — '
           'كل كارت بصورة وسطر واحد، والأعراض الكاملة تحت زرار التفاصيل.</p>'
           '</div><div class="phero-img"><img src="%s" alt="أمراض الموز"></div></div></div>'
           '<div class="wrap page-body">'
           '<div class="stats"><div class="stat"><b>%s</b><span>كارت على الموز</span></div>'
           '<div class="stat"><b>%s</b><span>مرض فطري وبكتيري</span></div>'
           '<div class="stat"><b>%s</b><span>آفة حشرة ونيماتودا</span></div>'
           '<div class="stat"><b>%s</b><span>فيروس ونقص عناصر</span></div></div>'
           % (an(len(items)), opt_path((items[0].get('images') or [''])[0]),
              an(len(items)),
              an(sum(1 for c in items if c.get('sec') in ('fungal', 'bacterial'))),
              an(sum(1 for c in items if c.get('sec') in ('insects', 'nematode', 'other'))),
              an(sum(1 for c in items if c.get('sec') in ('viral', 'deficiency'))))
           + grid + tips_html
           + '<div class="prevnext"><a class="pn" href="seeds.html">→ الصفحة ٣٠: البذور والتقاوي</a>'
             '<a class="pn" href="crop-sugarbeet.html">الصفحة ٣٢: بنجر السكر ←</a></div>'
           '</div></section>')

head = re.sub(r'<title>.*?</title>', '<title>أمراض وآفات الموز — %s كارت بالصور | اجروتيك جروب</title>' % an(len(items)),
              PREFIX, count=1, flags=re.S)
head = re.sub(r'<meta name="description" content="[^"]*"',
              '<meta name="description" content="%s كارت مرض وآفة على الموز بالصور والأعراض وبرنامج المكافحة، مقسّمة أمراض وآفات وفيروسات ونقص عناصر."' % an(len(items)),
              head, count=1)
io.open(OUT + '/crop-banana.html', 'w', encoding='utf-8').write(head + section + SUFFIX)
print('cards', len(items), '| linked to a real disease page:', sum(1 for c in items if slug_for(c['name'].replace(' (BBTV)', '')) if c['name'].endswith('(BBTV)')) if False else sum(1 for c in items if (slug_for(c['name'].replace(' (BBTV)', '')) if c['name'].endswith('(BBTV)') else slug_for(c['name']))))
print('bytes', os.path.getsize(OUT + '/crop-banana.html'))
