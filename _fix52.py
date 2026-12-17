#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""دفعة ٥٢: الكارتين المليانين — الجديدة تحل محل الأقدم والملف اللي اتشال يتمسح."""
import json, os

ROOT = '/downloads/hv2'
P = ROOT + '/data/crop-content.json'
cc = json.load(open(P, encoding='utf-8'))
SLOTS = ['img'] + ['img%d' % i for i in range(2, 7)]

JOBS = [
    ('guava', 'تبقع-الاوراق', 'images/amrad/guava-تبقع-الاوراق-2.webp'),
    ('pomegranate', 'تبقع-الاوراق', 'images/amrad/pomegranate-تبقع-الاوراق-2.webp'),
]
for crop, eid, new in JOBS:
    ent = next((e for e in cc[crop]['entries'] if e['id'] == eid), None)
    if not ent:
        print('NO CARD', crop, eid)
        continue
    old = (ent.get(SLOTS[0]) or '').split('?')[0]
    for i in range(len(SLOTS) - 1):
        a, b = SLOTS[i], SLOTS[i + 1]
        ent[a] = ent.get(b)
        ent[a + '_source'] = ent.get(b + '_source')
        ent[a + '_page'] = ent.get(b + '_page')
    ent[SLOTS[-1]] = new
    ent[SLOTS[-1] + '_source'] = ''
    print('replaced oldest in', crop, eid, ':', old, '->', new)
    still = any(old == ((x.get(k) or '').split('?')[0])
                for v in cc.values() if isinstance(v, dict)
                for x in (v.get('entries') or [])
                for k in ['img'] + ['img%d' % i for i in range(2, 9)])
    if old and not still and os.path.exists(ROOT + '/' + old):
        os.remove(ROOT + '/' + old)
        print('  deleted displaced', old)
json.dump(cc, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
