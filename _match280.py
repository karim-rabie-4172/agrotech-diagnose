# -*- coding: utf-8 -*-
import csv, io, json, os, re, unicodedata

ROOT = '/downloads/hv2'
rows = list(csv.DictReader(io.open('/downloads/cards280-6ff93e2e.csv', encoding='utf-8-sig')))
cc = json.load(io.open(os.path.join(ROOT, 'data/crop-content.json'), encoding='utf-8'))
idx = json.load(io.open(os.path.join(ROOT, 'data/amrad/index.json'), encoding='utf-8'))
ar2key = {c['ar']: c['key'] for c in idx['crops']}


def norm(s):
    s = unicodedata.normalize('NFKC', s or '')
    s = re.sub(r'[\(\)\[\]]', ' ', s)
    for a, b in (('أ', 'ا'), ('إ', 'ا'), ('آ', 'ا'), ('ة', 'ه'), ('ى', 'ي'), ('ـ', '')):
        s = s.replace(a, b)
    s = re.sub(r'[^\w\u0600-\u06FF ]', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()


idname = {}
for ck, pg in cc.items():
    if not isinstance(pg, dict):
        continue
    for e in (pg.get('entries') or []):
        if isinstance(e, dict) and e.get('id'):
            idname[(ck, e['id'])] = e.get('name_ar') or ''

cards = {}
for c in idx['crops']:
    p = os.path.join(ROOT, 'data/amrad/%s.json' % c['key'])
    if not os.path.exists(p):
        continue
    for k in json.load(io.open(p, encoding='utf-8')):
        cards.setdefault(c['key'], []).append((k['name'], len(k.get('images') or []), norm(k['name'])))

two, one, miss = [], [], []
for r in rows:
    key = ar2key.get(r['crop'].strip(), r['crop'].strip())
    nm = idname.get((key, r['card_id'].strip())) or r['card_title']
    t = norm(nm)
    lst = cards.get(key, [])
    hit = None
    for n, i, nn in lst:
        if nn == t:
            hit = (n, i)
            break
    if not hit:
        for n, i, nn in lst:
            if t and (t in nn or nn in t):
                hit = (n, i)
                break
    if not hit:
        miss.append(r)
        continue
    (two if hit[1] >= 2 else one).append((r, hit[0], hit[1]))

print('rows', len(rows), '| matched', len(two) + len(one), '| 2+ images', len(two),
      '| <2', len(one), '| unmatched', len(miss))
print('miss sample:', [(m['crop'], m['card_title']) for m in miss[:6]])

with io.open('/downloads/cards280-remaining.csv', 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['card_id', 'crop', 'card_title', 'page_path', 'card_name_on_site', 'images_now'])
    for r, nm, i in sorted(one, key=lambda x: (x[0]['crop'], x[0]['card_title'])):
        w.writerow([r['card_id'], r['crop'], r['card_title'], r.get('page_path', ''), nm, i])
    for r in miss:
        w.writerow([r['card_id'], r['crop'], r['card_title'], r.get('page_path', ''), '—', '?'])
print('remaining rows', len(one) + len(miss))

# also write the done list for reference
with io.open('/downloads/cards280-done.csv', 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['card_id', 'crop', 'card_title', 'page_path', 'card_name_on_site', 'images_now'])
    for r, nm, i in sorted(two, key=lambda x: (x[0]['crop'], x[0]['card_title'])):
        w.writerow([r['card_id'], r['crop'], r['card_title'], r.get('page_path', ''), nm, i])
