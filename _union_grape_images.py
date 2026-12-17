# -*- coding: utf-8 -*-
"""يدمج صور كروت العنب (اتحاد) بين النسخة السابقة والحالية بدل ما الجديدة تمسح القديمة.

- أي صورة كانت موجودة واختفت من الملف الجديد ترجع.
- أي صورة جديدة تتضاف.
- سطر المصدر والترخيص لكل صورة يفضل مربوط بيها.
"""
import json
import os
import subprocess

old = json.loads(subprocess.run(['git', 'show', 'HEAD~1:data/amrad/grape.json'],
                                capture_output=True, text=True).stdout)
path = 'data/amrad/grape.json'
new = json.load(open(path, encoding='utf-8'))
oldmap = {c['name']: c for c in old}


def cred_map(card):
    ims = card.get('images') or []
    srcs = card.get('img_srcs') or []
    lics = card.get('img_licenses') or []
    fallback = card.get('img_src') or ''
    out = {}
    for i, im in enumerate(ims):
        out[os.path.basename(im)] = (srcs[i] if i < len(srcs) and srcs[i] else fallback,
                                     lics[i] if i < len(lics) else '')
    return out


changed = []
for c in new:
    o = oldmap.get(c['name'])
    if not o:
        continue
    old_imgs = [im for im in (o.get('images') or [])]
    new_imgs = [im for im in (c.get('images') or [])]
    if not old_imgs:
        continue
    oc, nc = cred_map(o), cred_map(c)
    union = list(new_imgs)
    for im in old_imgs:
        if im not in union:
            union.append(im)
    if union == new_imgs:
        continue
    srcs, lics = [], []
    for im in union:
        b = os.path.basename(im)
        src, lic = nc.get(b) or oc.get(b) or (c.get('img_src') or '', '')
        srcs.append(src)
        lics.append(lic)
    c['images'] = union
    c['img_srcs'] = srcs
    c['img_licenses'] = lics
    changed.append((c['name'], len(new_imgs), len(union)))

json.dump(new, open(path, 'w', encoding='utf-8'), ensure_ascii=False)
print('union applied to', len(changed), 'cards:', changed)
print('grape images total:', sum(len(c.get('images') or []) for c in new))
