# -*- coding: utf-8 -*-
"""قرار كريم: «الذرة الرفيعة» محصول مستقل (مفتاحه sorghum)، و«محاصيل الحبوب» تتشال
وكارت الأصداء يروح لمحصول «القمح»."""
import io
import json
import os
import re

ROOT = os.path.dirname(os.path.abspath(__file__))
IDX = os.path.join(ROOT, 'data', 'amrad', 'index.json')
idx = json.load(io.open(IDX, encoding='utf-8'))


def find(pred):
    return [c for c in idx['crops'] if pred(c)]


# 1) كارت الأصداء → القمح
grain = find(lambda c: c['ar'] == 'محاصيل الحبوب')
wheat = find(lambda c: c['key'] == 'wheat')[0]
if grain:
    gkey = grain[0]['key']
    gpath = os.path.join(ROOT, 'data', 'amrad', gkey + '.json')
    wpath = os.path.join(ROOT, 'data', 'amrad', 'wheat.json')
    gcards = json.load(io.open(gpath, encoding='utf-8')) if os.path.exists(gpath) else []
    wcards = json.load(io.open(wpath, encoding='utf-8'))
    names = set(c['name'] for c in wcards)
    moved = []
    for c in gcards:
        c['crop'] = 'القمح'
        if c['name'] in names:
            for i, w in enumerate(wcards):
                if w['name'] == c['name']:
                    wcards[i] = c
        else:
            wcards.append(c)
            moved.append(c['name'])
    json.dump(wcards, io.open(wpath, 'w', encoding='utf-8'), ensure_ascii=False)
    if os.path.exists(gpath):
        os.remove(gpath)
    idx['crops'] = [c for c in idx['crops'] if c['key'] != gkey]
    counts = {}
    for c in wcards:
        counts[c['sec']] = counts.get(c['sec'], 0) + 1
    wheat['n'] = len(wcards)
    wheat['counts'] = counts
    print('grain crop removed | wheat now', len(wcards), '| moved:', moved)

# 2) مفتاح «الذرة الرفيعة» يبقى sorghum
sor = find(lambda c: c['ar'] == 'الذرة الرفيعة')
if sor:
    old = sor[0]['key']
    oldpath = os.path.join(ROOT, 'data', 'amrad', old + '.json')
    newpath = os.path.join(ROOT, 'data', 'amrad', 'sorghum.json')
    if os.path.exists(oldpath) and not os.path.exists(newpath):
        os.rename(oldpath, newpath)
    sor[0]['key'] = 'sorghum'
    hp = os.path.join(ROOT, 'amrad.html')
    h = io.open(hp, encoding='utf-8').read()
    h = h.replace('data-key="%s" type="button" data-crop="الذرة الرفيعة"' % old,
                  'data-key="sorghum" type="button" data-crop="الذرة الرفيعة"')
    io.open(hp, 'w', encoding='utf-8').write(h)
    print('sorghum key:', old, '-> sorghum | button:', 'data-key="sorghum"' in h)

json.dump(idx, io.open(IDX, 'w', encoding='utf-8'), ensure_ascii=False)
print('crops', len(idx['crops']), '| total', sum(c['n'] for c in idx['crops']))
