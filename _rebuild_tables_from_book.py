# -*- coding: utf-8 -*-
"""يبني جدول المستحضرات لكل كارت مرض من data/book2026.json (توصيات لجنة المبيدات 2026)
بنفس صيغة كروت الطماطم الأربعة: كل صف برقم صفحته، ومفيش صف بيتشال."""
import json, re, collections, io, os

ROOT = os.path.dirname(os.path.abspath(__file__))

def norm(s):
    s = (s or '').strip()
    s = re.sub(r'[\u064B-\u0652\u0670\u0640]', '', s)
    s = re.sub(r'[أإآ]', 'ا', s)
    s = s.replace('ى', 'ي').replace('ة', 'ه').replace('ؤ', 'و').replace('ئ', 'ي')
    s = re.sub(r'[^\w\u0600-\u06FF ]', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()

amrad = json.load(io.open(os.path.join(ROOT, 'data/amrad.json'), encoding='utf-8'))
book = json.load(io.open(os.path.join(ROOT, 'data/book2026.json'), encoding='utf-8'))
crops = json.load(io.open(os.path.join(ROOT, 'data/crops.json'), encoding='utf-8'))
k2ar = {c['key']: (c.get('name_ar') or c.get('name')) for c in crops if isinstance(c, dict) and c.get('key')}

# crop -> pest -> rows
by = collections.defaultdict(lambda: collections.defaultdict(list))
for p in book['products']:
    for r in (p.get('crops') or []):
        ar = r.get('crop') or k2ar.get(r.get('crop_key') or '') or ''
        key = norm(ar)
        if not key:
            continue
        row = {
            'reg_no': r.get('reg_no') or '',
            'trade': p.get('trade') or '',
            'form': ('%s %s' % (p.get('form') or '', p.get('conc') or '')).strip(),
            'actives': p.get('active') or '',
            'actives_ar': p.get('active_ar') or '',
            'rate': r.get('rate') or r.get('rate_raw') or '',
            'phi': r.get('phi'),
            'who': r.get('who') or '',
            'page': r.get('page'),
            'conf': r.get('conf') or '',
            'pest': r.get('pest') or '',
        }
        by[key][norm(row['pest'])].append(row)

def rows_for(card):
    cn, pn = norm(card.get('crop')), norm(card.get('name'))
    pests = by.get(cn) or {}
    if not pests or not pn:
        return [], []
    hits = [p for p in pests if p == pn]
    if not hits:
        hits = [p for p in pests if p and (p in pn or pn in p) and abs(len(p) - len(pn)) <= 14]
    rows, pages, seen = [], set(), set()
    for p in sorted(hits):
        for r in pests[p]:
            k = (r['reg_no'], r['trade'], r['rate'])
            if k in seen:
                continue
            seen.add(k)
            rows.append(r)
            if r.get('page'):
                pages.add(int(r['page']))
    rows.sort(key=lambda r: (r.get('page') or 0, r['trade']))
    return rows, sorted(pages)

def ar(n):
    return str(n).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))

total_cards = got_cards = total_rows = 0
per_crop = collections.Counter()
for sec in amrad['sections']:
    for card in sec.get('cards', []):
        total_cards += 1
        rows, pages = rows_for(card)
        if not rows:
            continue
        clean = []
        for r in rows:
            clean.append({
                'reg_no': r['reg_no'], 'trade': r['trade'], 'form': r['form'],
                'actives': r['actives'], 'actives_ar': r['actives_ar'],
                'rate': r['rate'], 'phi': r['phi'], 'page': r['page'],
            })
        pages_s = ar(pages[0]) if len(pages) == 1 else '%s–%s' % (ar(pages[0]), ar(pages[-1]))
        card['rebuild'] = {'rows': clean, 'page': pages[0], 'pages': pages_s}
        got_cards += 1
        total_rows += len(clean)
        per_crop[card.get('crop')] += 1

json.dump(amrad, io.open(os.path.join(ROOT, 'data/amrad.json'), 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
print('cards', total_cards, 'with book tables', got_cards, 'rows', total_rows)
print('crops covered', len(per_crop))
print(per_crop.most_common(12))
