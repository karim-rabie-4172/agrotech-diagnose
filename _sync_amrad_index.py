# -*- coding: utf-8 -*-
"""مزامنة index.json + amrad.json من ملفات المحاصيل (مصدر الحقيقة) + تنظيف تكرارات كروت النشرات."""
import io, json, os

ROOT = os.path.dirname(os.path.abspath(__file__))
idxp = os.path.join(ROOT, 'data', 'amrad', 'index.json')
mp = os.path.join(ROOT, 'data', 'amrad.json')
idx = json.load(io.open(idxp, encoding='utf-8'))
master = json.load(io.open(mp, encoding='utf-8'))
secs = {s['key']: s for s in master['sections']}

tot = 0
live_keys = set()          # (crop, name) لكروت النشرات الموجودة فعلاً في ملفات المحاصيل
for c in idx['crops']:
    p = os.path.join(ROOT, 'data', 'amrad', c['key'] + '.json')
    if not os.path.exists(p):
        continue
    cards = json.load(io.open(p, encoding='utf-8'))
    counts = {}
    for x in cards:
        counts[x['sec']] = counts.get(x['sec'], 0) + 1
        if x.get('bulletin'):
            live_keys.add((x.get('crop'), x.get('name')))
    c['n'] = len(cards)
    c['counts'] = counts
    tot += len(cards)

# 1) شيل أي كارت نشرة في الماستر مش موجود في ملفات المحاصيل (تكرار أو اسم قديم)
for sk, sv in secs.items():
    sv['cards'][:] = [y for y in sv['cards']
                      if not (y.get('bulletin') and (y.get('crop'), y.get('name')) not in live_keys)]

# 2) ضيف/حدّث كروت النشرات من ملفات المحاصيل
for c in idx['crops']:
    p = os.path.join(ROOT, 'data', 'amrad', c['key'] + '.json')
    if not os.path.exists(p):
        continue
    for x in json.load(io.open(p, encoding='utf-8')):
        if not x.get('bulletin'):
            continue
        for sk, sv in secs.items():
            sv['cards'][:] = [y for y in sv['cards']
                              if not (y.get('bulletin') and y.get('crop') == x['crop'] and y.get('name') == x['name'])]
        secs[x['sec']]['cards'].append(x)

json.dump(idx, io.open(idxp, 'w', encoding='utf-8'), ensure_ascii=False)
json.dump(master, io.open(mp, 'w', encoding='utf-8'), ensure_ascii=False)
print('TOTAL', tot, '| master', sum(len(s['cards']) for s in master['sections']), '| crops', len(idx['crops']))
for k in ('potato', 'tomato', 'onion', 'cucumber', 'strawberry', 'citrus', 'sugarbeet', 'maize', 'mango'):
    e = [c for c in idx['crops'] if c['key'] == k]
    if e:
        print(' ', k, e[0]['ar'], e[0]['n'])
