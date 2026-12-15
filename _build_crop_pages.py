import io, json, os, re, html

ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)

crops = json.load(io.open('data/crops.json', encoding='utf-8'))
content = json.load(io.open('data/crop-content.json', encoding='utf-8'))
counts = json.load(io.open('data/crop-counts.json', encoding='utf-8'))
mistakes = json.load(io.open('data/crop-mistakes.json', encoding='utf-8'))
SEC = {'veg': 'خضروات', 'fruit': 'فواكه', 'field': 'محاصيل حقلية'}

shell = io.open('about-ref.html', encoding='utf-8').read()
HEAD = shell[:shell.index('</head>')]
H0 = shell.index('<header class="hd">'); H1 = shell.index('</header>') + len('</header>')
HEADER = shell[H0:H1]
FOOTER = shell[shell.index('<div class="tb tb-bot">'):]

CSS = io.open('_crop_page.css', encoding='utf-8').read()


def fix_urls(t):
    def rep(m):
        a, u = m.group(1), m.group(2)
        if u.startswith(('http', '//', '#', 'mailto:', 'tel:', 'data:', '../')):
            return m.group(0)
        return '%s="../%s"' % (a, u)
    t = re.sub(r'(href|src)="([^"]+)"', rep, t)
    t = t.replace('url(images/', 'url(../images/')
    return t


def trim(s, n):
    s = ' '.join((s or '').split())
    if len(s) <= n:
        return s
    cut = s[:n]
    cut = cut[:cut.rfind(' ')] if ' ' in cut else cut
    return cut.rstrip('،. ') + '…'


def guide_of(c):
    for cd in (c.get('cardData') or []):
        if cd.get('id') == c.get('guide'):
            return cd
    return None


KIND_CLS = {'مرض فطري': 'f', 'مرض بكتيري': 'b', 'فيروس': 'v', 'فيتوبلازما': 'v',
            'حشرة': 'i', 'أكاروس': 'i', 'نيماتودا': 'n', 'حشيشة': 'w',
            'نقص عنصري': 'd', 'اضطراب فيسيولوجي': 'd', 'اضطراب وراثي': 'd'}

made = 0
for c in crops:
    k, name, sec = c['key'], c['name'], c['section']
    ent = (content.get(k) or {}).get('entries') or []
    n = (counts.get(k) or {}).get('n', 0)
    g = guide_of(c)
    intro = trim((g or {}).get('desc') or '', 200) or ('بطاقات %s: الأمراض والآفات ونقص العناصر وأخطاء المكافحة.' % name)

    cards = []
    for e in ent[:18]:
        kind = e.get('kind') or ''
        sym = trim(e.get('symptoms') or '', 230)
        if not sym:
            continue
        rows = ['<p class="sym">%s</p>' % html.escape(sym)]
        if e.get('timing'):
            rows.append('<p class="tm"><b>التوقيت:</b> %s</p>' % html.escape(trim(e['timing'], 130)))
        cul = ((e.get('control') or {}).get('cultural') or '')
        if cul:
            rows.append('<p class="cl"><b>المكافحة الزراعية:</b> %s</p>' % html.escape(trim(cul, 150)))
        cards.append('''<article class="ec">
  <div class="eh"><h3>%s</h3><span class="kc %s">%s</span></div>
  %s
</article>''' % (html.escape(e.get('name_ar') or ''), KIND_CLS.get(kind, 'd'), html.escape(kind), ''.join(rows)))

    mis = []
    for pair in (mistakes.get(k) or [])[:5]:
        if not isinstance(pair, list) or len(pair) < 2:
            continue
        mis.append('<li><b>%s</b><span>%s</span></li>' % (html.escape(trim(pair[0], 90)), html.escape(trim(pair[1], 110))))

    guide_block = ''
    if g:
        pdf = '../' + g['pdf'] if g.get('pdf') else ''
        guide_block = '''<section class="wrap gb"><div class="gbox">
  <div><h2>%s</h2><p>%s</p></div>
  %s
</div></section>''' % (html.escape(g.get('title') or 'دليل الزراعة'),
                       html.escape(trim(g.get('desc') or '', 240)),
                       ('<a class="gbtn" href="%s" target="_blank" rel="noopener">افتح الدليل (PDF) <svg viewBox="0 0 24 24"><path d="M12 4v12"/><path d="m7 11 5 5 5-5"/><path d="M4 20h16"/></svg></a>' % pdf) if pdf else '')

    head = HEAD.replace('<title>من نحن — اجرو تيك جروب | AgroTech Group</title>',
                        '<title>%s — دليل المحاصيل | اجرو تيك جروب</title>' % name)
    head = re.sub(r'<meta name="description" content="[^"]*">',
                  '<meta name="description" content="%s: %s">' % (name, html.escape(trim(intro, 130))), head)
    head += '\n<style>' + CSS + '</style>\n'

    body = '''<body>
%s

<section class="ph-hero"><div class="wrap">
  <div class="bc"><a href="crops.html">دليل المحاصيل</a> <span>/</span> %s</div>
  <h1>%s</h1>
  <p>%s</p>
</div></section>

<section class="wrap cstats"><div class="cs">
  <div><b class="n">%d</b><span>بطاقة تشخيص للمحصول</span></div>
  <div><b class="n">%d</b><span>بطاقة معروضة في الصفحة</span></div>
  <div><b>%s</b><span>القسم</span></div>
</div></section>

<section class="wrap pgc"><h2 class="h2s">أهم الأمراض والآفات</h2>
  <p class="sub">الأعراض كما تظهر في الحقل، والتوقيت، والمكافحة الزراعية. البطاقات الكاملة بالصور في دليل الأمراض.</p>
  <div class="egrid">%s</div>
</section>

%s

%s

%s
''' % (HEADER, html.escape(name), html.escape(name), html.escape(intro), n, len(cards),
       SEC[sec], ''.join(cards),
       ('<section class="wrap pgc"><h2 class="h2s">أخطاء شائعة</h2><ul class="mist">%s</ul></section>' % ''.join(mis)) if mis else '',
       guide_block,
       FOOTER)

    out = fix_urls(head + body)
    io.open('preview/crop-%s.html' % k, 'w', encoding='utf-8').write(out)
    made += 1

print('crop pages written:', made)
