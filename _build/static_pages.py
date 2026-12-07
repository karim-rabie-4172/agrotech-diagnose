#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""توليد صفحات ثابتة (SSG) لكل محصول وكل مرض من نفس بيانات الموقع.
المحتوى بيبقى في HTML نفسه — جوجل يشوفه من غير جافاسكريبت."""
import json, os, re, html, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = lambda p: os.path.join(ROOT, 'data', p)
VER = '221'
SITE = 'https://karim-rabie-4172.github.io/agrotech-diagnose/'

def load(name):
    with open(D(name), encoding='utf-8') as f: return json.load(f)

def norm(s):
    s = str(s or '').lower()
    s = re.sub(r'[\u064B-\u0652]', '', s)
    s = s.replace('أ','ا').replace('إ','ا').replace('آ','ا').replace('ى','ي').replace('ة','ه')
    return re.sub(r'\s+', ' ', s).strip()

def esc(s):
    return html.escape(str('' if s is None else s), quote=True)

def cell(s):
    s = '' if s is None else str(s).strip()
    return esc(s) if s else '—'

# ---------- الشرائح المشتركة ----------
src = open(os.path.join(ROOT,'crop.html'), encoding='utf-8').read()
HEAD = src[:src.index('<div class="page-hero">')]
FOOT = src[src.index('<footer>'):]
FOOT = re.sub(r'<script>(?:(?!</script>).)*</script>', '', FOOT, flags=re.S)  # سكربتات الصفحة الديناميكية
FOOT = re.sub(r'<script src="js/crop-tiles\.js[^"]*"[^>]*></script>', '', FOOT)
HEAD = HEAD.replace('v=219','v='+VER).replace('v=220','v='+VER)
# شيل بلوك كروت المحاصيل اللي بيتولّد بالجافاسكريبت (مش محتاجينه في صفحة ثابتة)
HEAD = re.sub(r'<section[^>]*id="ct-sec".*?</section>', '', HEAD, flags=re.S)
HEAD = re.sub(r'<div[^>]*id="ct-sec".*?</div>\s*(?=<)', '', HEAD, flags=re.S)
FOOT = FOOT.replace('v=219','v='+VER).replace('v=220','v='+VER)

def page(title, desc, canonical, h1, kicker, body, crumbs, jsonld_extra=''):
    head = HEAD
    head = re.sub(r'<title>.*?</title>', '<title>%s</title>' % esc(title), head, count=1, flags=re.S)
    head = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % esc(desc), head, count=1)
    head = re.sub(r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="%s">' % esc(title), head, count=1)
    head = re.sub(r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="%s">' % esc(desc), head, count=1)
    head = re.sub(r'<meta property="og:url" content="[^"]*">', '<meta property="og:url" content="%s">' % canonical, head, count=1)
    head = re.sub(r'<meta name="twitter:title" content="[^"]*">', '<meta name="twitter:title" content="%s">' % esc(title), head, count=1)
    head = re.sub(r'<meta name="twitter:description" content="[^"]*">', '<meta name="twitter:description" content="%s">' % esc(desc), head, count=1)
    head = re.sub(r'<link rel="canonical" href="[^"]*">', '<link rel="canonical" href="%s">' % canonical, head, count=1)
    ld = json.dumps({"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":crumbs}, ensure_ascii=False)
    hero = ('<div class="page-hero"><div class="wrap">'
            '<p class="kicker">%s</p><h1>%s</h1><p>%s</p>'
            '<div class="crop-index"><a href="index.html?v=%s">الرئيسية</a>'
            '<a href="crop.html?v=%s">كل المحاصيل</a>'
            '<a href="diseases.html?v=%s">الأمراض والآفات</a>'
            '<a href="book2026.html?v=%s">كتاب 2026</a></div></div></div>') % (
            esc(kicker), esc(h1), esc(desc), VER, VER, VER, VER)
    return (head + hero + '<section class="library-page"><div class="wrap">' + body +
            '<p class="calc-disclaimer">المصدر: التوصيات المعتمدة لمكافحة الآفات الزراعية — لجنة مبيدات الآفات الزراعية، وزارة الزراعة واستصلاح الأراضي (إصدار 2025 وكتاب 2026). '
            'الخانة الفاضية معناها إن القيمة مش موجودة في البيانات المنشورة، مش صفر. راجع ملصق العبوة ورقم التسجيل قبل أي استخدام.</p>'
            '</div></section>'
            '<script type="application/ld+json">%s</script>' % ld +
            FOOT)

# ---------- البيانات ----------
crops = load('crops.json')
rates = load('library.json')
b26   = load('book2026.json').get('products', [])
dimgs = load('disease-images.json')
extra = load('extra-pests.json')
weeds = load('weeds.json').get('groups', [])
cal   = load('calendar.json').get('crops', [])
groups= load('active-groups.json')

def split_actives(s):
    return [re.sub(r'\d+(\.\d+)?\s*%', '', x).strip() for x in re.split(r'\s*\+\s*', str(s or '')) if x.strip()]

def groups_for(active):
    out, seen = [], set()
    for a in split_actives(active):
        k = norm(a)
        c = (groups.get('canonical') or {}).get(k)
        for g in (groups.get('by_active') or {}).get(c or k, []) or []:
            key = '%s %s' % (g.get('committee'), g.get('code'))
            if key not in seen:
                seen.add(key); out.append({'label': key, 'name': g.get('name','')})
    return out

def gtext(active):
    g = groups_for(active)
    return ' · '.join(x['label'] for x in g) if g else '—'

def squash(s):
    return re.sub(r'\s+','', norm(s))

def is_generic(name):
    n = norm(name)
    return ('—' in n) or (' - ' in n) or n in ('حشرات','امراض','حشائش') or ('معامله بذره' in n)

KNOWN = {}
KNOWN_SQ = {}
for r in rates:
    if r.get('pest'):
        KNOWN[norm(r['pest'])] = r['pest']; KNOWN_SQ[squash(r['pest'])] = r['pest']

def clean_pest(s):
    t = re.sub(r'\s+',' ', str(s or '')).strip()
    t = re.sub(r'^\)+','',t); t = re.sub(r'\s*الآفة$','',t); t = re.sub(r'^النيماتودانيماتودا','نيماتودا',t)
    if t.count('(') != t.count(')'):
        idx = [i for i in (t.find('('), t.find(')')) if i > -1]
        if idx and min(idx) > 2: t = t[:min(idx)].strip()
    w = t.split(' ')
    if len(w) == 2 and len(w[1]) <= 2: t = w[0] + w[1]
    if len(t) > 40 or len(t) < 3 or re.search(r'\s\.', t): return ''
    if re.search(r'آ[^\s]|[^\s]آ', t) or 'الآفة' in t or re.search(r'\)\s*\S+\(', t): return ''
    if t.startswith('(') or re.search(r'الإصابة|مظهر|الأعراض', t): return ''
    t = re.sub(r'\s+(الحشرات|الأكاروسات|الاكاروسات|الأمراض|الامراض)$','',t).strip()
    if re.search(r'\sفى$', t): return ''
    if any(len(x) < 2 for x in t.split(' ')): return ''
    if KNOWN_SQ.get(squash(t)): return KNOWN_SQ[squash(t)]
    base = re.sub(r'\s*\([^)]*\)?\s*$','',t).strip()
    if base and base != t and KNOWN.get(norm(base)): return KNOWN[norm(base)]
    return t

# صفوف موحّدة (library + book2026)
rows = []
for r in rates:
    rate = r.get('rate')
    if isinstance(rate, dict): rate = rate.get('raw') or rate.get('value')
    rows.append({'crop': r.get('crop',''), 'pest': r.get('pest',''), 'trade': r.get('trade',''),
                 'active': r.get('active',''), 'rate': rate, 'phi': r.get('phi'),
                 'page': r.get('book_page') or r.get('page'), 'file': r.get('file',''),
                 'pdf_page': r.get('pdf_page'), 'reg_no': r.get('reg_no'), 'yr': None})
for p in b26:
    for c in (p.get('crops') or []):
        cp = clean_pest(c.get('pest'))
        if not cp: continue
        rows.append({'crop': c.get('crop',''), 'pest': cp, 'trade': p.get('trade',''),
                     'active': p.get('active',''), 'rate': c.get('rate_calc') or c.get('rate'),
                     'phi': c.get('phi'), 'page': c.get('page'), 'file': '', 'pdf_page': None,
                     'reg_no': c.get('reg_no'), 'yr': 2026, 'key': c.get('crop_key',''),
                     'pest_type': c.get('pest_type','')})

# فهرس الآفات/الأمراض (نفس قواعد agro-search.js)
MERGE = {norm('حشيشة السعد'):'السعد (حشيشة السعد)', norm('السعد'):'السعد (حشيشة السعد)',
         norm('نيماتودا التدهور البطئ (في الأشجار المثمرة)'):'نيماتودا التدهور البطئ',
         norm('نيماتودا التدهور البطئ (في الغرس الحديث)'):'نيماتودا التدهور البطئ'}
DROP = {norm('تجفيف المجموع الخضرى للنبات')}
pests = {}
for r in rows:
    if not r['pest']: continue
    k = norm(r['pest'])
    if k in DROP: continue
    name = MERGE.get(k) or r['pest']
    if is_generic(name) or name.startswith('معاملة بذرة'): continue
    k = norm(name)
    e = pests.setdefault(k, {'key':k,'name':name,'n':0,'crops':{},'trades':[],'actives':[],'types':set(),'names':{}})
    e['names'][name] = e['names'].get(name,0)+1
    e['n'] += 1
    if r['crop']: e['crops'][r['crop']] = e['crops'].get(r['crop'],0)+1
    if r['trade'] and r['trade'] not in e['trades']: e['trades'].append(r['trade'])
    if r['active'] and r['active'] not in e['actives']: e['actives'].append(r['active'])
    if r.get('pest_type'): e['types'].add(r['pest_type'])

def base(s):
    x = re.sub(r'\([^)]*\)', ' ', str(s or ''))
    return norm(re.sub(r'\s+',' ',x).strip().lstrip('ال'))

dimgs_by_name, dimgs_by_base = {}, {}
for d in dimgs:
    if not d.get('disease'): continue
    dimgs_by_name.setdefault(norm(d['disease']), d)
    b = base(d['disease'])
    if b and b not in dimgs_by_base: dimgs_by_base[b] = d
    for a in (d.get('aliases') or []):
        dimgs_by_name.setdefault(norm(a), d)
        ab = base(a)
        if ab: dimgs_by_base.setdefault(ab, d)

extra_by_name = {}
for e in extra:
    extra_by_name[norm(e.get('name',''))] = e
    for a in (e.get('aliases') or []): extra_by_name.setdefault(norm(a), e)

for k,e in pests.items():
    if e['names']:
        e['name'] = max(e['names'], key=lambda x: e['names'][x])

# ---------- شرائح عربية لاسم الملف ----------
TR = {'ا':'a','أ':'a','إ':'e','آ':'a','ب':'b','ت':'t','ث':'th','ج':'g','ح':'h','خ':'kh','د':'d','ذ':'dh',
      'ر':'r','ز':'z','س':'s','ش':'sh','ص':'s','ض':'d','ط':'t','ظ':'z','ع':'a','غ':'gh','ف':'f','ق':'q',
      'ك':'k','ل':'l','م':'m','ن':'n','ه':'h','و':'w','ي':'y','ى':'a','ة':'a','ء':'','ئ':'e','ؤ':'o',' ':'-'}
def slugify(s):
    out = []
    for ch in str(s):
        if ch in TR: out.append(TR[ch])
        elif ch.isascii() and (ch.isalnum() or ch in '-_'): out.append(ch)
        elif ch in '()،,.،/\\': out.append('-')
    s2 = re.sub(r'-+','-',''.join(out)).strip('-')
    return s2 or 'x'

# آفات إضافية (extra-pests) اللي مش موجودة في الجداول
for x in extra:
    if not x.get('name'): continue
    k = norm(x['name'])
    if k in pests: continue
    e = {'key':k,'name':x['name'],'n':len(x.get('products') or []),'crops':{c:1 for c in (x.get('crops') or [])},
         'trades':[p.get('trade') for p in (x.get('products') or []) if p.get('trade')][:10],
         'actives':(x.get('actives') or [])[:6],'types':{x.get('type','')},'extra':True}
    pests[k] = e

# ---------- تنظيف المولّد سابقاً ----------
for f in os.listdir(ROOT):
    if re.match(r'^(crop|dis)-[a-z0-9-]+\.html$', f):
        os.remove(os.path.join(ROOT,f))

# ---------- توليد صفحات المحاصيل ----------
crop_rows = {}
for r in rows:
    if r['crop']: crop_rows.setdefault(r['crop'], []).append(r)

crop_pages = []
used_slugs = set()
for c in crops:
    name = c['name']
    key = c['key']
    rs = crop_rows.get(name, [])
    # آفات المحصول
    byp = {}
    for r in rs:
        if not r['pest']: continue
        nm = MERGE.get(norm(r['pest'])) or r['pest']
        byp.setdefault(norm(nm), {'name':nm,'rows':[]})['rows'].append(r)
    nprod = len({norm(r['trade'])+'|'+norm(r['active']) for r in rs if r['trade']})
    npest = len(byp)
    wrows = []
    for g in weeds:
        if norm(g.get('crop','')) in (norm(name), norm('حشائش '+name)) or (g.get('key') and g.get('key')==key):
            wrows.extend(g.get('rows') or [])
    calrow = next((x for x in cal if norm(x.get('crop_ar',''))==norm(name) or x.get('key')==key), None)
    months = calrow.get('months') if calrow else None
    MONTHS = ['يناير','فبراير','مارس','أبريل','مايو','يونيو','يوليو','أغسطس','سبتمبر','أكتوبر','نوفمبر','ديسمبر']

    body = ['<div class="group-head"><h3>الآفات والأمراض المسجّلة على %s</h3><span class="group-count">%d آفة · %d مستحضر</span></div>' % (esc(name), npest, nprod)]
    if not byp:
        body.append('<p class="calc-out">مفيش صفوف مسجّلة للمحصول ده في البيانات المنشورة.</p>')
    for k, e in sorted(byp.items(), key=lambda x: -len(x[1]['rows'])):
        rows_html = []
        for r in e['rows'][:40]:
            rows_html.append('<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (
                cell(r['trade']), cell(r['active']), cell(gtext(r['active'])), cell(r['rate']),
                (str(r['phi'])+' يوم') if r['phi'] not in (None,'') else '—', cell(r['reg_no']), cell(r['page'])))
        slug = slugify(e['name']); 
        body.append('<div class="group-head" style="margin-top:16px"><h3><a href="dis-%s.html">%s</a></h3><span class="group-count">%d صف</span></div>' % (slug, esc(e['name']), len(e['rows'])))
        body.append('<div style="overflow:auto"><table class="lib-table"><thead><tr><th>المستحضر</th><th>المادة الفعالة</th><th>مجموعة المقاومة</th><th>المعدل</th><th>فترة الأمان</th><th>رقم التسجيل</th><th>ص</th></tr></thead><tbody>%s</tbody></table></div>' % ''.join(rows_html))

    if wrows:
        body.append('<div class="group-head" style="margin-top:22px"><h3>الحشائش المسجّلة في %s</h3><span class="group-count">%d صف</span></div>' % (esc(name), len(wrows)))
        wl = []
        seenw = set()
        for w in wrows:
            k2 = norm(w.get('pest',''))
            if k2 in seenw: continue
            seenw.add(k2)
            wl.append('<li>%s — <b>%s</b> (%s) %s</li>' % (esc(w.get('pest','')), esc(w.get('trade','')), esc(w.get('active','')), esc(w.get('rate','') or '')))
        body.append('<ul class="calc-card" style="font-size:13.5px;line-height:2">%s</ul>' % ''.join(wl))
        body.append('<p><a class="btn-link" href="weeds.html?crop=%s">كل جدول الحشائش لـ%s ←</a></p>' % (esc(name), esc(name)))

    if months:
        ml = []
        for i, mm in enumerate(months):
            if mm:
                ml.append('<li><b>%s:</b> %s</li>' % (MONTHS[i], '، '.join(esc(x.get('pest','')) for x in mm)))
        if ml:
            body.append('<div class="group-head" style="margin-top:22px"><h3>مواعيد المكافحة على مدار السنة</h3><span class="group-count">من نصوص التوصيات</span></div>')
            body.append('<ul class="calc-card" style="font-size:13.5px;line-height:2">%s</ul>' % ''.join(ml))

    body.append('<div class="group-head" style="margin-top:22px"><h3>روابط سريعة</h3><span class="group-count">%s</span></div>' % esc(name))
    body.append('<p style="line-height:2.2"><a class="btn-link" href="crop.html?crop=%s">صفحة %s التفاعلية ←</a> '
                '<a class="btn-link" href="book2026.html?crop=%s">مبيدات كتاب 2026 لـ%s ←</a> '
                '<a class="btn-link" href="myfarm.html">مزرعتي ←</a> '
                '<a class="btn-link" href="program.html">برنامج الرش ←</a></p>' % (esc(name), esc(name), esc(name), esc(name)))

    title = '%s — الأمراض والآفات والمبيدات المسجّلة | أجرو تيك' % name
    desc = 'كل الآفات والأمراض المسجّلة على %s (%d آفة، %d مستحضر): المادة الفعالة، مجموعة المقاومة FRAC/IRAC، المعدل، فترة الأمان، ورقم التسجيل — من توصيات لجنة المبيدات.' % (name, npest, nprod)
    fname = 'crop-%s.html' % key
    out = page(title, desc, SITE+fname, '%s — الآفات والأمراض والمبيدات' % name, 'محصول', ''.join(body),
               [{"@type":"ListItem","position":1,"name":"الرئيسية","item":SITE},
                {"@type":"ListItem","position":2,"name":"المحاصيل","item":SITE+'crop.html'},
                {"@type":"ListItem","position":3,"name":name,"item":SITE+fname}])
    open(os.path.join(ROOT, fname), 'w', encoding='utf-8').write(out)
    crop_pages.append((fname, name, npest, nprod))

# ---------- توليد صفحات الأمراض ----------
dis_pages = []
for k, e in pests.items():
    name = e['name']
    slug = slugify(name)
    n = 2
    while slug in used_slugs: slug = '%s-%d' % (slugify(name), n); n += 1
    used_slugs.add(slug)
    fname = 'dis-%s.html' % slug
    rs = [r for r in rows if r['pest'] and (norm(MERGE.get(norm(r['pest'])) or r['pest']) == k)]
    d_img = dimgs_by_name.get(norm(name)) or dimgs_by_base.get(base(name))
    ex = extra_by_name.get(norm(name)) or extra_by_name.get(base(name))
    body = []
    if ex:
        body.append('<div class="group-head"><h3>الأعراض والوصف</h3><span class="group-count">%s</span></div>' % esc(ex.get('type','')))
        body.append('<div class="calc-card" style="font-size:14px;line-height:2">%s</div>' % esc(ex.get('symptoms','')))
        if ex.get('timing'):
            body.append('<div class="calc-card" style="margin-top:8px;font-size:13.5px;line-height:2"><b>التوقيت:</b> %s</div>' % esc(ex['timing']))
    if d_img and d_img.get('img'):
        body.append('<p><img src="%s" alt="%s" loading="lazy" style="max-width:100%%;border-radius:12px"></p>' % (esc(d_img['img']), esc(name)))
    body.append('<div class="group-head" style="margin-top:18px"><h3>المحاصيل اللي بتظهر عليها</h3><span class="group-count">%d محصول</span></div>' % len(e['crops']))
    cl = []
    cmap = {c['name']: c['key'] for c in crops}
    for cn, cnt in sorted(e['crops'].items(), key=lambda x: -x[1]):
        ck = cmap.get(cn)
        cl.append('<a class="crop-chip" href="%s">%s (%d)</a>' % ('crop-%s.html' % ck if ck else 'crop.html?crop=%s' % esc(cn), esc(cn), cnt))
    body.append('<div class="crop-grid">%s</div>' % ''.join(cl))
    body.append('<div class="group-head" style="margin-top:22px"><h3>المستحضرات المسجّلة</h3><span class="group-count">%d صف</span></div>' % len(rs))
    trs = []
    for r in rs[:120]:
        trs.append('<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (
            cell(r['crop']), cell(r['trade']), cell(r['active']), cell(gtext(r['active'])),
            cell(r['rate']), (str(r['phi'])+' يوم') if r['phi'] not in (None,'') else '—', cell(r['reg_no'])))
    body.append('<div style="overflow:auto"><table class="lib-table"><thead><tr><th>المحصول</th><th>المستحضر</th><th>المادة الفعالة</th><th>مجموعة المقاومة</th><th>المعدل</th><th>فترة الأمان</th><th>رقم التسجيل</th></tr></thead><tbody>%s</tbody></table></div>' % ''.join(trs))
    body.append('<p style="margin-top:14px;line-height:2.2"><a class="btn-link" href="diseases.html?q=%s">بحث الأمراض التفاعلي ←</a> '
                '<a class="btn-link" href="camera.html">شخّص بالصورة ←</a> '
                '<a class="btn-link" href="spray-weather.html">الطقس والرش ←</a></p>' % esc(name))
    title = '%s — الأعراض والمحاصيل والمبيدات المسجّلة | أجرو تيك' % name
    desc = '%s: الأعراض، المحاصيل اللي بتصيبها (%d)، والمستحضرات المسجّلة بمادتها الفعالة ومجموعة المقاومة والمعدل وفترة الأمان.' % (name, len(e['crops']))
    out = page(title, desc, SITE+fname, name, 'مرض / آفة', ''.join(body),
               [{"@type":"ListItem","position":1,"name":"الرئيسية","item":SITE},
                {"@type":"ListItem","position":2,"name":"الأمراض والآفات","item":SITE+'diseases.html'},
                {"@type":"ListItem","position":3,"name":name,"item":SITE+fname}])
    open(os.path.join(ROOT, fname), 'w', encoding='utf-8').write(out)
    dis_pages.append((fname, name, len(rs)))

# ---------- sitemap ----------
sm_path = os.path.join(ROOT,'sitemap.xml')
sm = open(sm_path, encoding='utf-8').read()
have = set(re.findall(r'<loc>(.*?)</loc>', sm))
add = []
for fname, *_ in crop_pages:
    add.append((SITE+fname, '0.9'))
for fname, *_ in dis_pages:
    add.append((SITE+fname, '0.7'))
new = []
for url, pr in add:
    if url in have: continue
    new.append('  <url><loc>%s</loc><lastmod>2026-12-07</lastmod><changefreq>monthly</changefreq><priority>%s</priority></url>' % (url, pr))
sm = sm.replace('</urlset>', '\n'.join(new) + '\n</urlset>')
open(sm_path,'w',encoding='utf-8').write(sm)

# ---------- فهرس ثابت للصفحات ----------
idx_body = ['<div class="group-head"><h3>كل صفحات المحاصيل الثابتة</h3><span class="group-count">%d</span></div>' % len(crop_pages),
            '<div class="crop-grid">%s</div>' % ''.join('<a class="crop-chip" href="%s">%s (%d آفة)</a>' % (f, esc(n), npest) for f, n, npest, _ in crop_pages),
            '<div class="group-head" style="margin-top:22px"><h3>كل صفحات الأمراض والآفات</h3><span class="group-count">%d</span></div>' % len(dis_pages),
            '<div class="crop-grid">%s</div>' % ''.join('<a class="crop-chip" href="%s">%s</a>' % (f, esc(n)) for f, n, _ in dis_pages)]
open(os.path.join(ROOT,'pages-all.html'),'w',encoding='utf-8').write(
    page('كل الصفحات — محاصيل وأمراض | أجرو تيك','فهرس كل صفحات المحاصيل والأمراض الثابتة على موقع أجرو تيك.',SITE+'pages-all.html',
         'كل الصفحات','فهرس',''.join(idx_body),
         [{"@type":"ListItem","position":1,"name":"الرئيسية","item":SITE},
          {"@type":"ListItem","position":2,"name":"كل الصفحات","item":SITE+'pages-all.html'}]))
sm = open(sm_path, encoding='utf-8').read()
if SITE+'pages-all.html' not in sm:
    sm = sm.replace('</urlset>','  <url><loc>%s</loc><lastmod>2026-12-07</lastmod><changefreq>weekly</changefreq><priority>0.6</priority></url>\n</urlset>' % (SITE+'pages-all.html'))
    open(sm_path,'w',encoding='utf-8').write(sm)

print('crops', len(crop_pages), 'diseases', len(dis_pages), 'sitemap urls', sm.count('<loc>'))
