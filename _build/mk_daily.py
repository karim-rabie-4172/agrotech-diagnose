#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يبني data/daily-pool.json + js/daily.js + بلوك «النهاردة» في index.html.

كل حاجة من بيانات الموقع نفسها (صفحات الأمراض الثابتة، تصنيف FRAC/IRAC/HRAC،
كتاب التوصيات 2026). مفيش أي حاجة مكتوبة من برة البيانات.
"""
import json, os, re, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V = '245'

def load(p):
    return json.load(open(os.path.join(ROOT, p), encoding='utf-8'))

def clean_name(t):
    t = str(t or '').strip()
    t = re.sub(r'^[\s\)\]\(\[\.,،\-–0-9%]+', '', t)
    t = re.sub(r'\s+', ' ', t).strip()
    return t

pages = load('_build/seo/pages.json')
groups_raw = load('data/active-groups.json')
actives_ar = load('data/actives-ar.json')
book = load('data/book2026.json')['products']
lib = load('data/library.json')

# ---------- ١) الأمراض: بس الصور اللي اسم ملفها مطابق للمحصول (أو اسم بديل معروف)
ALIAS = {'bean': 'beans', 'lubia': 'cowpea', 'beet': 'sugarbeet',
         'watermelon': 'melon-watermelon', 'corn': 'maize', 'orange': 'citrus'}
BAD = set()   # اتصلحت صورة الندوة المتأخرة (Wikimedia, Howard F. Schwartz)

diseases = []
for p in pages:
    if p.get('type') != 'disease' or p['file'] in BAD:
        continue
    img = p.get('img') or ''
    m = re.match(r'images/gallery/([a-z0-9\-]+?)-b\d+', img)
    if not m:
        continue                      # صور images/pests: مش متأكدين منها → مستبعدة
    pre = m.group(1)
    if pre != p['crop_key'] and ALIAS.get(pre) != p['crop_key']:
        continue
    row = (p.get('rows') or [{}])[0]
    diseases.append([
        p['disease'], p['crop'], img, p['file'],
        row.get('active') or '', row.get('rate') or '',
        row.get('phi') if row.get('phi') is not None else '',
        (p.get('source_pdf') or '') + (' ص' + str(p['source_page']) if p.get('source_page') else ''),
    ])

# ---------- ٢) مجموعات المقاومة
by_active = groups_raw['by_active']
gmap = collections.OrderedDict()
for active, gl in by_active.items():
    for g in gl:
        key = (g['committee'], g['code'], g['name'])
        d = gmap.setdefault(key, {'actives': [], 'url': g.get('url') or ''})
        d['actives'].append(active)

lib_actives = collections.Counter()
for r in lib:
    for a in re.split(r'\s*\+\s*', str(r.get('active') or '')):
        a = re.sub(r'\s*\d+([.,]\d+)?\s*%', '', a).strip()
        if a:
            lib_actives[a.lower()] += 1

def ar_name(a):
    v = actives_ar.get(a.lower())
    return v[0] if v else a

groups = []
for (com, code, name), d in gmap.items():
    present = [a for a in d['actives'] if a in lib_actives]
    if not present:
        continue
    present.sort(key=lambda a: -lib_actives[a])
    groups.append([com, code.replace(';', ' / '), name, len(present),
                   [[ar_name(a), a] for a in present[:6]], d['url']])
groups.sort(key=lambda g: (g[0], g[1]))

# ---------- ٣) المواد الفعالة
active_rows = collections.defaultdict(lambda: {'trades': [], 'rates': collections.Counter(),
                                               'phi': [], 'crops': set(), 'pages': []})
for r in book:
    act = str(r.get('active') or '').strip()
    if not act:
        continue
    key = act.lower()
    a = active_rows[key]
    if r.get('trade') and r['trade'] not in a['trades']:
        a['trades'].append(r['trade'])
    for c in (r.get('crops') or []):
        if c.get('rate'):
            a['rates'][c['rate']] += 1
        if c.get('phi') not in (None, ''):
            a['phi'].append(c['phi'])
        if c.get('crop'):
            a['crops'].add(c['crop'])
    if len(a['pages']) < 1:
        a['pages'].append([r.get('trade') or '', r.get('form') or '', r.get('conc') or '',
                           r.get('reg_no') or '', (r.get('crops') or [{}])[0].get('page') or ''])

actives = []
for key, a in active_rows.items():
    if not a['trades']:
        continue
    parts = [x.strip().lower() for x in re.split(r'\s*\+\s*', key) if x.strip()]
    comp_groups = []
    for pt in parts:
        gl = by_active.get(pt) or []
        if gl:
            g0 = gl[0]
            comp_groups.append('%s %s %s' % (ar_name(pt), g0['committee'], g0['code']))
    g = by_active.get(key) or []
    g = g[0] if g else None
    rate = a['rates'].most_common(1)[0][0] if a['rates'] else ''
    phi = ''
    if a['phi']:
        lo, hi = min(a['phi']), max(a['phi'])
        phi = str(lo) if lo == hi else '%s–%s' % (lo, hi)
    actives.append([key, ar_name(key), (g or {}).get('committee') or '',
                    (g or {}).get('code') or '', (g or {}).get('name') or '',
                    rate, phi, a['trades'][:6], len(a['crops']), comp_groups])
actives.sort(key=lambda x: x[0])

# ---------- ٤) المستحضرات (كتاب ٢٠٢٦ — فيه رقم التسجيل المصري وشكل التحضير)
products = []
for r in book:
    trade = clean_name(r.get('trade'))
    act = (r.get('active') or '').strip()
    crops = r.get('crops') or []
    if not trade or not act or act == '—' or not crops:
        continue
    if re.search(r'\d{3,}', trade) or re.search(r'\d+\s*%', trade) or len(trade) < 3:
        continue                      # اسم تجاري مش سليم (بقايا استخراج من PDF)
    pest = clean_name((crops[0] or {}).get('pest'))
    if '(' in pest or ')' in pest:
        pest = re.split(r'[()]', pest)[0].strip()
    c = crops[0]
    products.append([
        trade, act, r.get('active_ar') or '', r.get('form') or '', r.get('conc') or '',
        c.get('reg_no') or '', c.get('rate_calc') or c.get('rate') or '',
        c.get('phi') if c.get('phi') not in (None, '') else '',
        c.get('crop') or '', pest,
        c.get('page') or '', len(crops),
    ])
_cnt = collections.Counter(x[0] for x in products)
STOP = {'المكافحة', 'مبيد', 'حشائش', 'أمراض', 'الامراض', 'الأمراض', 'الحشائش', 'مكافحة'}
products = [x for x in products if x[0] not in STOP and _cnt[x[0]] <= 2]
products.sort(key=lambda x: x[0])

pool = {
    'v': V,
    'epoch': '2026-01-01',
    'diseases': diseases,
    'groups': groups,
    'actives': actives,
    'products': products,
}
out = os.path.join(ROOT, 'data/daily-pool.json')
json.dump(pool, open(out, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('diseases', len(diseases), 'groups', len(groups), 'actives', len(actives),
      'products', len(products), 'bytes', os.path.getsize(out))
