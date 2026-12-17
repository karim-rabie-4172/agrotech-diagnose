#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يشيل أي صورة مكررة من كروت الأمراض ومن خانات كروت صفحات المحاصيل."""
import glob, json, os

ROOT = '/downloads/hv2'
fixed = 0
for f in glob.glob(ROOT + '/data/amrad/*.json'):
    cards = json.load(open(f, encoding='utf-8'))
    ch = False
    for c in cards:
        if not isinstance(c, dict):
            continue
        imgs = c.get('images') or []
        srcs = c.get('img_srcs') or []
        lics = c.get('img_licenses') or []
        seen, ki, ks, kl = set(), [], [], []
        for i, im in enumerate(imgs):
            b = os.path.basename(im)
            if b in seen:
                print('dup amrad', f.split('/')[-1], c['name'], im)
                ch = True
                continue
            seen.add(b)
            ki.append(im); ks.append(srcs[i] if i < len(srcs) else ''); kl.append(lics[i] if i < len(lics) else '')
        if len(ki) != len(imgs):
            c['images'] = ki
            c['img_srcs'] = ks
            c['img_licenses'] = kl
            c['img_src'] = ks[0] if ks else ''
            fixed += 1
    if ch:
        json.dump(cards, open(f, 'w', encoding='utf-8'), ensure_ascii=False)

P = ROOT + '/data/crop-content.json'
cc = json.load(open(P, encoding='utf-8'))
SLOTS = ['img'] + ['img%d' % i for i in range(2, 9)]
for crop, v in cc.items():
    if not isinstance(v, dict):
        continue
    for e in (v.get('entries') or []):
        seen = set()
        for s in SLOTS:
            p = (e.get(s) or '').split('?')[0]
            if not p:
                continue
            b = os.path.basename(p)
            if b in seen:
                print('dup page', crop, e['id'], s, p)
                e.pop(s, None)
                e.pop(s + '_source', None)
                e.pop(s + '_page', None)
                fixed += 1
            else:
                seen.add(b)
json.dump(cc, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('fixed', fixed)
