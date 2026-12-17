#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json, os

ROOT = '/downloads/hv2'
P = ROOT + '/data/crop-content.json'
cc = json.load(open(P, encoding='utf-8'))

ORPHANS = [
    ('garlic', 'الانزلاق-القشري-الثوم', 'images/disease-crops/garlic-الانزلاق-القشري-الثوم-4.jpg'),
    ('onion', 'العفن-الاسود-Black-mold', 'images/disease-crops/onion-العفن-الاسود-Black-mold-4.jpg'),
    ('strawberry', 'اعفان-الثمار', 'images/disease-crops/strawberry-اعفان-الثمار-4.jpg'),
    ('cabbage', None, 'images/disease-crops/cabbage-leptosphaeria-maculans-4.jpg'),
]
for crop, eid, path in ORPHANS:
    if not os.path.exists(ROOT + '/' + path):
        print('MISSING', path)
        continue
    if eid is None:
        # ابحث عن كارت فيه نفس الاسم بدون -4
        base = os.path.basename(path)[:-6]
        cands = [e for e in cc[crop]['entries']
                 if any((e.get(k) or '').split('?')[0].endswith(base + '.jpg') or
                        (e.get(k) or '').split('?')[0].endswith(base + '-2.jpg') for k in ('img', 'img2', 'img3', 'img4'))]
        if len(cands) != 1:
            print('AMBIGUOUS', crop, base, len(cands))
            continue
        eid = cands[0]['id']
    ent = next((e for e in cc[crop]['entries'] if e['id'] == eid), None)
    if not ent:
        print('NO ENTRY', crop, eid)
        continue
    if ent.get('img4'):
        print('img4 busy', crop, eid, ent['img4'])
        continue
    ent['img4'] = path
    print('SET img4', crop, eid, '->', path)
json.dump(cc, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
