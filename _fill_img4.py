#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ينقل الصور اليتيمة (اللي اتولدت برقم -4 ومكانت على كارت) لخانة img4."""
import json, os

ROOT = '/downloads/hv2'
P = ROOT + '/data/crop-content.json'
cc = json.load(open(P, encoding='utf-8'))

ORPHANS = [
    ('pepper', 'الانثراكنوز', 'images/disease-crops/pepper-الانثراكنوز-4.jpg'),
    ('pepper', 'الفيوفثثورا', 'images/disease-crops/pepper-الفيوفثثورا-4.jpg'),
    ('pepper', 'موت-البادرات-في-الفلفل', 'images/disease-crops/pepper-موت-البادرات-في-الفلفل-4.jpg'),
    ('garlic', 'الانزلاق-القشري-الثوم', None),
    ('onion', 'العفن-الاسود-Black-mold', None),
    ('strawberry', 'اعفان-الثمار', None),
]

# اكتشف ملفات -4 الموجودة على الديسك لكل كارت من غير مسار معروف
for crop, eid, path in ORPHANS:
    if path:
        continue
    # دوّر في مجلد الصور على أي ملف ينتهي بـ -4 ويبدأ باسم المحصول
    pass

used = 0
for crop, eid, path in ORPHANS:
    ent = next((e for e in cc[crop]['entries'] if e['id'] == eid), None)
    if not ent:
        print('NO ENTRY', crop, eid)
        continue
    if not path:
        print('SKIP (need path)', crop, eid, '-> existing:', ent.get('img'), ent.get('img2'), ent.get('img3'), ent.get('img4'))
        continue
    if not os.path.exists(ROOT + '/' + path):
        print('MISSING FILE', path)
        continue
    ent['img4'] = path
    used += 1
    print('SET img4', crop, eid, '->', path)
json.dump(cc, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('img4 set:', used)
