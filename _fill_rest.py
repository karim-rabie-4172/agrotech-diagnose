#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import glob, json, os, re

ROOT = '/downloads/hv2'
P = ROOT + '/data/crop-content.json'
cc = json.load(open(P, encoding='utf-8'))

def fill(crop, eid, path):
    ent = next((e for e in cc[crop]['entries'] if e['id'] == eid), None)
    if not ent:
        print('NO ENTRY', crop, eid); return
    if not os.path.exists(ROOT + '/' + path):
        print('MISSING', path); return
    for k in ['img'] + ['img%d' % i for i in range(2, 9)]:
        if (ent.get(k) or '').split('?')[0] == path:
            print('already on card', eid, k); return
    for k in ['img'] + ['img%d' % i for i in range(2, 9)]:
        if not ent.get(k):
            ent[k] = path
            print('SET', crop, eid, k, '=', path)
            return
    print('FULL', crop, eid)

fill('onion', 'اللطعه-الارجوانيه-في-البصل', 'images/disease-crops/onion-اللطعه-الارجوانيه-في-البصل-5.jpg')
fill('onion', 'اللطعه-الارجوانيه-في-البصل', 'images/disease-crops/onion-اللطعه-الارجوانيه-في-البصل-6.jpg')
fill('pepper', 'الفيوفثثورا', 'images/disease-crops/pepper-الفيوفثثورا-4.jpg')

json.dump(cc, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# فحص اليتامى في مجلدات صور الكروت فقط
used = set()
for crop, v in cc.items():
    if not isinstance(v, dict):
        continue
    for e in (v.get('entries') or []):
        for k in ['img'] + ['img%d' % i for i in range(2, 9)]:
            p = (e.get(k) or '').split('?')[0]
            if p:
                used.add(os.path.normpath(p))
for f in glob.glob(ROOT + '/data/amrad/*.json'):
    for c in json.load(open(f, encoding='utf-8')):
        if isinstance(c, dict):
            for im in (c.get('images') or []):
                used.add(os.path.normpath(im.split('?')[0]))
orph = []
for f in glob.glob(ROOT + '/images/disease-crops/*'):
    rel = os.path.relpath(f, ROOT)
    if re.search(r'-(480|640|360)\.(webp|jpg)$', rel):
        continue
    if os.path.normpath(rel) not in used:
        orph.append(rel)
print('orphans in images/disease-crops:', len(orph))
for o in sorted(orph)[:20]:
    print('  ', o)
