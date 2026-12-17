# -*- coding: utf-8 -*-
"""يعيد بناء data/amrad.json من ملفات المحاصيل (مصدر الحقيقة) عشان يختفي أي تكرار قديم."""
import io
import json
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
idx = json.load(io.open(os.path.join(ROOT, 'data', 'amrad', 'index.json'), encoding='utf-8'))
master = json.load(io.open(os.path.join(ROOT, 'data', 'amrad.json'), encoding='utf-8'))
titles = {s['key']: (s.get('title'), s.get('desc')) for s in master['sections']}
order = [s['key'] for s in master['sections']]

buckets = {k: [] for k in order}
for c in idx['crops']:
    p = os.path.join(ROOT, 'data', 'amrad', c['key'] + '.json')
    if not os.path.exists(p):
        continue
    for card in json.load(io.open(p, encoding='utf-8')):
        sec = card.get('sec') if card.get('sec') in buckets else 'other'
        buckets[sec].append(card)

master['sections'] = [{'key': k, 'title': titles[k][0], 'desc': titles[k][1], 'cards': buckets[k]}
                      for k in order]
json.dump(master, io.open(os.path.join(ROOT, 'data', 'amrad.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('master rebuilt:', sum(len(buckets[k]) for k in order), 'cards',
      {k: len(buckets[k]) for k in order})
