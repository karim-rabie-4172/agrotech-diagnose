# -*- coding: utf-8 -*-
"""يصنّف قايمة الـ٢٨٠ كارت: مطابق / مطابق محتمل (اسم مختلف) / مش موجود."""
import csv, io, json, os, re, unicodedata

ROOT = '/downloads/hv2'
rows = list(csv.DictReader(io.open('/downloads/cards280-6ff93e2e.csv', encoding='utf-8-sig')))
idx = json.load(io.open(os.path.join(ROOT, 'data/amrad/index.json'), encoding='utf-8'))
ar2key = {c['ar']: c['key'] for c in idx['crops']}


def toks(s):
    s = unicodedata.normalize('NFKC', s or '')
    s = re.sub(r'[\(\)\[\]،,\.]', ' ', s)
    for a, b in (('أ', 'ا'), ('إ', 'ا'), ('آ', 'ا'), ('ة', 'ه'), ('ى', 'ي')):
        s = s.replace(a, b)
    stop = ('في', 'من', 'على', 'مع', 'او', 'و')
    return set(w for w in re.sub(r'[^\w\u0600-\u06FF ]', ' ', s).split() if len(w) > 2 and w not in stop)


cards = {}
for c in idx['crops']:
    p = os.path.join(ROOT, 'data/amrad/%s.json' % c['key'])
    if not os.path.exists(p):
        continue
    for k in json.load(io.open(p, encoding='utf-8')):
        cards.setdefault(c['key'], []).append((k['name'], len(k.get('images') or []), toks(k['name'])))

exact, likely, none_ = [], [], []
for r in rows:
    key = ar2key.get(r['crop'].strip(), r['crop'].strip())
    t = toks(r['card_title'])
    best, bs = None, 0.0
    for n, i, ct in cards.get(key, []):
        if not t or not ct:
            continue
        sc = len(t & ct) / max(1, min(len(t), len(ct)))
        if sc > bs:
            bs, best = sc, (n, i)
    rec = (r, best[0] if best else '', best[1] if best else 0, round(bs, 2))
    subset = False
    if best:
        tset, cset = t, toks(best[0])
        if tset and cset and (tset <= cset or cset <= tset):
            subset = True
    if best and bs >= 0.75:
        exact.append(rec)
    elif best and subset and bs >= 0.5:
        likely.append(rec)
    else:
        none_.append(rec)

print('مطابق:', len(exact), '| فيهم 2+ صور:', sum(1 for x in exact if x[2] >= 2))
print('مطابق محتمل (اسم مختلف):', len(likely), '| فيهم 2+ صور:', sum(1 for x in likely if x[2] >= 2))
print('مش موجود:', len(none_))


def dump(path, header, data):
    with io.open(path, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(header)
        for x in data:
            w.writerow(x)


dump('/downloads/280-a-exact-single.csv',
     ['card_id', 'crop', 'card_title', 'page_path', 'card_name_on_site', 'images_now'],
     [[r['card_id'], r['crop'], r['card_title'], r.get('page_path', ''), n, i]
      for r, n, i, s in sorted(exact, key=lambda x: (x[0]['crop'], x[0]['card_title'])) if i < 2])

dump('/downloads/280-b-likely-same.csv',
     ['card_id', 'crop', 'card_title', 'page_path', 'closest_card_on_site', 'images_now', 'score'],
     [[r['card_id'], r['crop'], r['card_title'], r.get('page_path', ''), n, i, s]
      for r, n, i, s in sorted(likely, key=lambda x: (-x[3], x[0]['crop']))])

dump('/downloads/280-c-missing.csv',
     ['card_id', 'crop', 'card_title', 'page_path', 'closest_card_on_site', 'score'],
     [[r['card_id'], r['crop'], r['card_title'], r.get('page_path', ''), n, s]
      for r, n, i, s in sorted(none_, key=lambda x: (x[0]['crop'], x[0]['card_title']))])

print('wrote 3 CSVs')
print('likely sample:', [(x[0]['crop'], x[0]['card_title'], x[1], x[3]) for x in likely[:5]])
print('missing sample:', [(x[0]['crop'], x[0]['card_title']) for x in none_[:5]])
