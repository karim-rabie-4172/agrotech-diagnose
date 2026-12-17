#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يقيّد كل كارت صفحة محصول على ٤ صور (img..img4) ويبلغ بالزيادة."""
import json

P = '/downloads/hv2/data/crop-content.json'
cc = json.load(open(P, encoding='utf-8'))
KEYS = ['img'] + ['img%d' % i for i in range(2, 9)]
extra = []
for crop, v in cc.items():
    if not isinstance(v, dict):
        continue
    for e in (v.get('entries') or []):
        filled = [k for k in KEYS if e.get(k)]
        if len(filled) <= 4:
            continue
        keep = filled[:4]
        drop = filled[4:]
        for k in drop:
            extra.append((crop, e['id'], e[k]))
            e.pop(k, None)
            e.pop(k + '_source', None)
            e.pop(k + '_page', None)
        print('trimmed', crop, e['id'], 'kept', keep, 'dropped', drop)
json.dump(cc, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('cards trimmed:', len(extra))
for x in extra:
    print('  unused:', x[2])
