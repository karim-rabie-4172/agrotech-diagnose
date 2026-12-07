#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""توليد صفحات السيو الثابتة من _build/seo/pages.json (تسليم وكيل السيو).
194 صفحة: 69 محصول + 123 مرض + فهرسين، + sitemap.xml جديد."""
import json, os, re, html, glob, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = 'https://karim-rabie-4172.github.io/agrotech-diagnose/'
VER = open(os.path.join(ROOT,'js','defs.js'), encoding='utf-8').read()
VER = re.search(r"var V='(\d+)'", VER).group(1)
TODAY = datetime.date.today().isoformat()

def L(name): 
    with open(os.path.join(ROOT,'data',name), encoding='utf-8') as f: return json.load(f)
PAGES = json.load(open(os.path.join(ROOT,'_build','seo','pages.json'), encoding='utf-8'))
CROPS = {c['key']: c for c in L('crops.json')}
LIB = L('library.json')
B26 = L('book2026.json').get('products', [])
try:
    INTROS = L('crop-intros.json')
except Exception:
    INTROS = {}

def lib_rows(name):
    return sum(1 for r in LIB if r.get('crop') == name)

def book_rows(name):
    return sum(1 for p in B26 for c in (p.get('crops') or []) if c.get('crop') == name)

FILE_MAP = json.load(open(os.path.join(ROOT,'_build','seo','file-map.json'), encoding='utf-8'))

def pdf_link(row):
    f = (row.get('file') or '').strip()
    real = FILE_MAP.get(f, f)
    if real and os.path.exists(os.path.join(ROOT,'pdf',real)):
        pg = row.get('pdf_page')
        return '<a href="pdf/%s%s">PDF ص %s</a>' % (esc(real), ('#page=' + str(pg)) if pg else '', esc(pg))
    return '<span style="color:#a15c00">الملف قيد الإضافة — المصدر: الكتاب%s</span>' % (
        (' صفحة ' + str(row.get('book_page'))) if row.get('book_page') else '')

def esc(s): return html.escape(str('' if s is None else s), quote=True)
def rel(u): return u[len(BASE):] if u.startswith(BASE) else u
def v(u): return rel(u) + ('&' if '?' in rel(u) else '?') + 'v=' + VER

# ---------- الهيدر/الفوتر من صفحات الموقع نفسها ----------
src = open(os.path.join(ROOT,'crop.html'), encoding='utf-8').read()
HEAD = src[:src.index('<div class="page-hero">')]
HEAD = re.sub(r'<title>.*?</title>', '<title>__TITLE__</title>', HEAD, count=1, flags=re.S)
HEAD = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="__DESC__">', HEAD, count=1)
HEAD = re.sub(r'<link rel="canonical" href="[^"]*">', '<link rel="canonical" href="__CANON__">', HEAD, count=1)
HEAD = re.sub(r'<meta property="og:(title|description|url)" content="[^"]*">', '', HEAD)
HEAD = re.sub(r'<meta name="twitter:(title|description)" content="[^"]*">', '', HEAD)
HEAD = re.sub(r'<script type="application/ld\+json">.*?</script>', '', HEAD, flags=re.S)
HEAD = HEAD.replace('v=219','v='+VER).replace('v=220','v='+VER)
HEAD = re.sub(r'<section[^>]*id="ct-sec".*?</section>', '', HEAD, flags=re.S)
FOOT = src[src.index('<footer>'):]
FOOT = re.sub(r'<script[^>]*>.*?</script>', '', FOOT, flags=re.S)
FOOT = re.sub(r'<span class="site-ver"[^>]*>.*?</span>', '<span class="site-ver">v=%s</span>' % VER, FOOT, flags=re.S)
FOOT = FOOT.replace('</footer>', '''  <div class="wrap foot" style="margin-top:8px">
    <span><a href="crops.html?v=%s">فهرس المحاصيل</a> · <a href="diseases-index.html?v=%s">فهرس الأمراض</a></span>
  </div>
</footer>''' % (VER, VER), 1)

def schema_block(kind, url, name, desc, crumbs, items=None):
    blocks = [{
        "@context":"https://schema.org","@type":"WebPage","name":name,"description":desc,
        "url":url,"inLanguage":"ar","isPartOf":{"@type":"WebSite","name":"أجرو تيك للتنمية الزراعية","url":BASE},
        "about":{"@type":"Thing","name":name},
        "breadcrumb":{"@type":"BreadcrumbList","itemListElement":crumbs}
    },{
        "@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":crumbs
    }]
    if items:
        blocks.append({"@context":"https://schema.org","@type":"ItemList",
                       "name":name,"numberOfItems":len(items),
                       "itemListElement":[{"@type":"ListItem","position":i+1,"name":n,"url":u} for i,(n,u) in enumerate(items)]})
    return ''.join('<script type="application/ld+json">%s</script>' % json.dumps(b, ensure_ascii=False) for b in blocks)

def crumbs(*pairs):
    return [{"@type":"ListItem","position":i+1,"name":n,"item":u} for i,(n,u) in enumerate(pairs)]

def build(page, body, crumbs_, items=None, kicker=''):
    title, desc, h1 = page['title'], page['description'], page['h1']
    canon = page['url']
    head = HEAD.replace('__TITLE__', esc(title)).replace('__DESC__', esc(desc)).replace('__CANON__', canon)
    hero = ('<div class="page-hero"><div class="wrap">'
            '<p class="kicker">%s</p><h1>%s</h1><p>%s</p></div></div>' % (kicker, esc(h1), esc(desc)))
    out = head + hero + body + schema_block(page['type'], canon, title, desc, crumbs_) + FOOT
    open(os.path.join(ROOT, page['file']), 'w', encoding='utf-8').write(out)

MONTH_NOTE = ('<p class="calc-disclaimer">كل الأرقام من ملفات بيانات الموقع نفسها (توصيات لجنة مبيدات الآفات الزراعية — إصدار 2025 وكتاب 2026). '
              'الخانة الفاضية معناها إن القيمة مش موجودة في البيانات، مش صفر. راجع ملصق العبوة ورقم التسجيل قبل أي استخدام.</p>')

SECTIONS = {'veg':'الخضر','field':'المحاصيل الحقلية','fruit':'الفاكهة','herb':'الأعشاب','other':'محاصيل تانية'}

# ---------- صفحات المحاصيل ----------
by_crop_key = {}
for p in PAGES:
    if p['type'] == 'crop': by_crop_key[p['crop_key']] = p

crop_done = []
for p in [x for x in PAGES if x['type']=='crop']:
    key = p['crop_key']; c = CROPS.get(key, {})
    b = ['<section class="library-page"><div class="wrap">']
    intro = ((INTROS.get(key) or {}).get('intro') or '').strip()
    if intro:
        b.append('<p class="crop-intro" style="font-size:15px;line-height:2;margin:0 0 10px">%s</p>' % esc(intro))
    nr, nb = lib_rows(p['crop']), book_rows(p['crop'])
    b.append('<p class="crop-facts" style="font-size:13.5px;line-height:1.9;margin:0 0 4px;color:#0b2e22">'
             '<b>%d مستحضر مسجّل</b> في المكتبة على المحصول.</p>' % nr)
    b.append('<p class="crop-book" style="font-size:12.5px;color:#5b6b62;margin:0 0 12px">كتاب 2026: %d سطر على المحصول.</p>' % nb)
    b.append('<div class="crop-index">%s</div>' % ''.join(
        '<a href="%s">%s</a>' % (v(u), t) for t, u in [
            ('أمراض %s' % p['crop'], '#diseases'), ('برنامج الرش', BASE+'program.html'),
            ('حاسبة الرش', BASE+'spray.html'), ('حاسبة المحلول', BASE+'tank.html'),
            ('الحشائش', BASE+'weeds.html'), ('مواعيد المكافحة', BASE+'when.html'),
            ('المكتبة', BASE+'library.html'), ('فهرس المحاصيل', BASE+'crops.html')]))
    # الأمراض
    ds = p.get('diseases') or []
    b.append('<h2 id="diseases">أمراض %s المسجلة (%d)</h2>' % (esc(p['crop']), len(ds)))
    if ds:
        b.append('<div class="sl-rows">%s</div>' % ''.join(
            '<div class="sl-row"><div class="sl-main"><b><a href="%s">%s</a></b>'
            '<span class="sl-meta">%s</span></div></div>' % (v(d['url']), esc(d['name']), esc(d.get('desc','')))
            for d in ds))
    else:
        b.append('<p class="calc-out">مفيش أمراض مسجلة للمحصول ده في بيانات الموقع. '
                 'الصفحة دي فيها بطاقات الدليل والمستحضرات المسجلة على المحصول.</p>')
    # أشهر المستحضرات
    rows = p.get('top_rows') or []
    b.append('<h2>أشهر مستحضرات %s المسجلة</h2>' % esc(p['crop']))
    if rows:
        trs = ''.join('<tr><td data-l="الاسم التجاري">%s</td><td data-l="المادة الفعالة">%s</td><td data-l="المعدل">%s</td><td data-l="فترة الأمان">%s</td><td data-l="صفحة الكتاب">%s</td><td data-l="المصدر">%s</td></tr>' % (
            esc(r.get('trade')), esc(r.get('active')), esc(r.get('rate')),
            (str(r['phi']) if r.get('phi') not in (None,'') else '—'),
            esc(r.get('book_page')), pdf_link(r))
            for r in rows)
        b.append('<div class="refs-wrap"><table class="refs-table"><thead><tr><th>الاسم التجاري</th><th>المادة الفعالة</th>'
                 '<th>المعدل</th><th>فترة الأمان (يوم)</th><th>صفحة الكتاب</th><th>المصدر</th></tr></thead><tbody>%s</tbody></table></div>' % trs)
    else:
        b.append('<p class="calc-out">مفيش صفوف مبيدات مسجلة للمحصول ده في البيانات المنشورة.</p>')
    # بطاقات PDF
    cards = p.get('cards') or []
    if cards:
        b.append('<h2>بطاقات PDF عن %s</h2><div class="sl-rows">%s</div>' % (esc(p['crop']), ''.join(
            '<div class="sl-row"><div class="sl-main"><b><a href="%s">%s</a></b><span class="sl-meta">%s%s</span></div></div>' % (
                v(card.get('pdf','')), esc(card.get('title')), esc(card.get('desc','')),
                (' · ' + esc(card.get('count'))) if card.get('count') else '')
            for card in cards)))
    # محاصيل من نفس القسم
    same = [q for q in PAGES if q['type']=='crop' and q['section']==p['section'] and q['crop_key']!=key][:6]
    if same:
        b.append('<h2>محاصيل تانية في قسم %s</h2><div class="crop-grid">%s</div>' % (
            esc(SECTIONS.get(p['section'],'المحاصيل')),
            ''.join('<a class="crop-chip" href="%s">%s</a>' % (v(q['url']), esc(q['crop'])) for q in same)))
    b.append(MONTH_NOTE + '</div></section>')
    items = [(d['name'], d['url']) for d in ds]
    build(p, ''.join(b), crumbs(('الرئيسية', BASE), ('المحاصيل', BASE+'crops.html'), (p['crop'], p['url'])), items)
    crop_done.append(p)

# ---------- صفحات الأمراض ----------
dis_done = []
for p in [x for x in PAGES if x['type']=='disease']:
    b = ['<section class="library-page"><div class="wrap">']
    if p.get('img'):
        b.append('<p><img src="%s" alt="%s" loading="lazy" style="max-width:100%%;border-radius:14px">%s</p>' % (
            v(BASE + p['img']), esc('%s في %s' % (p['disease'], p['crop'])),
            ('<span class="calc-disclaimer">%s</span>' % esc(p['credit'])) if p.get('credit') else ''))
    rows = p.get('rows') or []
    lo, hi = p.get('phi_min'), p.get('phi_max')
    phi_txt = ('فترة أمان من %s إلى %s يوم' % (lo, hi)) if lo not in (None,'') and hi not in (None,'') else 'فترة الأمان مش مسجلة'
    b.append('<p style="font-size:15px;line-height:2">%s: <b>%d مستحضر</b> مسجل في الكتاب، %s.</p>' % (
        esc(p['disease']), len(rows), esc(phi_txt)))
    b.append('<div class="crop-index"><a href="%s">دليل %s</a><a href="%s">برنامج الرش</a>'
             '<a href="%s">حاسبة الرش</a><a href="%s">فهرس الأمراض</a></div>' % (
        v(BASE + 'crop-%s.html' % p['crop_key']), esc(p['crop']), v(BASE+'program.html'),
        v(BASE+'spray.html'), v(BASE+'diseases-index.html')))
    b.append('<h2>المستحضرات المسجلة (%d)</h2>' % len(rows))
    if rows:
        trs = ''.join('<tr><td data-l="الاسم التجاري">%s</td><td data-l="المادة الفعالة">%s</td><td data-l="المعدل">%s</td><td data-l="فترة الأمان">%s</td><td data-l="صفحة الكتاب">%s</td><td data-l="المصدر">%s</td></tr>' % (
            esc(r.get('trade')), esc(r.get('active')), esc(r.get('rate')),
            (str(r['phi']) if r.get('phi') not in (None,'') else '—'),
            esc(r.get('book_page')), pdf_link(r))
            for r in rows)
        b.append('<div class="refs-wrap"><table class="refs-table"><thead><tr><th>الاسم التجاري</th><th>المادة الفعالة</th>'
                 '<th>المعدل</th><th>فترة الأمان (يوم)</th><th>صفحة الكتاب</th><th>المصدر</th></tr></thead><tbody>%s</tbody></table></div>' % trs)
    else:
        b.append('<p class="calc-out">مفيش مستحضرات مسجلة للمرض ده في بيانات الكتاب.</p>')
    sib = (p.get('siblings') or [])[:8]
    if sib:
        b.append('<h2>أمراض تانية في %s</h2><div class="sl-rows">%s</div>' % (esc(p['crop']), ''.join(
            '<div class="sl-row"><div class="sl-main"><b><a href="%s">%s</a></b></div></div>' % (v(s['url']), esc(s['name']))
            for s in sib)))
    b.append(MONTH_NOTE + '</div></section>')
    items = [(r.get('trade',''), '') for r in rows]
    build(p, ''.join(b), crumbs(('الرئيسية', BASE), ('الأمراض', BASE+'diseases-index.html'),
                                (p['crop'], BASE+'crop-%s.html' % p['crop_key']), (p['disease'], p['url'])),
          [(r.get('trade',''), p['url']) for r in rows])
    dis_done.append(p)

# ---------- الفهرسان ----------
for p in [x for x in PAGES if x['type']=='hub']:
    b = ['<section class="library-page"><div class="wrap">']
    links = [rel(u) for u in (p.get('links') or [])]
    if p['file'] == 'crops.html':
        groups = {}
        for f in links:
            key = f.replace('crop-','').replace('.html','')
            sec = CROPS.get(key, {}).get('section','other')
            groups.setdefault(sec, []).append((CROPS.get(key,{}).get('name', key), f))
        for sec, arr in groups.items():
            b.append('<h2>%s (%d)</h2><div class="crop-grid">%s</div>' % (esc(SECTIONS.get(sec,'محاصيل')), len(arr),
                     ''.join('<a class="crop-chip" href="%s">%s</a>' % (v(f), esc(n)) for n, f in arr)))
    else:
        groups = {}
        for f in links:
            key = f.replace('disease-','').split('-')[0]
            groups.setdefault(key, []).append((CROPS.get(key,{}).get('name', key), f))
        for key in sorted(groups, key=lambda k: CROPS.get(k,{}).get('name','')):
            arr = groups[key]
            b.append('<h2>%s (%d مرض)</h2><div class="crop-grid">%s</div>' % (
                esc(CROPS.get(key,{}).get('name', key)), len(arr),
                ''.join('<a class="crop-chip" href="%s">%s</a>' % (v(f), esc(f.replace('disease-','').split('-',1)[1].replace('-',' '))) for n, f in arr)))
    b.append(MONTH_NOTE + '</div></section>')
    build(p, ''.join(b), crumbs(('الرئيسية', BASE), (p['h1'], p['url'])),
          [(rel(u), u) for u in (p.get('links') or [])])

# ---------- sitemap ----------
old = []
for f in sorted(glob.glob(os.path.join(ROOT,'*.html'))):
    n = os.path.basename(f)
    if n.startswith(('crop-','disease-','pages-all')): continue
    old.append((BASE+n, '0.8', 'weekly'))
new = [(p['url'], '0.9' if p['type']=='hub' else ('0.8' if p['type']=='crop' else '0.7'), 'monthly')
       for p in PAGES]
pdfs = [(BASE+'pdf/'+os.path.basename(f), '0.5', 'yearly') for f in sorted(glob.glob(os.path.join(ROOT,'pdf','*.pdf')))]
seen, urls = set(), []
for u, pr, cf in old + new + pdfs:
    if u in seen: continue
    seen.add(u); urls.append((u, pr, cf))
xml = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for u, pr, cf in urls:
    xml.append('  <url><loc>%s</loc><lastmod>%s</lastmod><changefreq>%s</changefreq><priority>%s</priority></url>' % (esc(u), TODAY, cf, pr))
xml.append('</urlset>')
open(os.path.join(ROOT,'sitemap.xml'),'w',encoding='utf-8').write('\n'.join(xml)+'\n')
print('crops', len(crop_done), 'diseases', len(dis_done), 'sitemap', len(urls))
