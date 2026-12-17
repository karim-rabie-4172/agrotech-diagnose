#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""فحص: كل مسار صورة مذكور في البيانات لازم يكون موجود على الديسك."""
import glob, json, os

missing = []
for f in glob.glob('/downloads/hv2/data/amrad/*.json'):
    for c in json.load(open(f, encoding='utf-8')):
        if not isinstance(c, dict):
            continue
        for im in (c.get('images') or []):
            p = im.split('?')[0]
            if p and not os.path.exists('/downloads/hv2/' + p):
                missing.append((f.split('/')[-1], c.get('name'), im))
for f in glob.glob('/downloads/hv2/data/library-diseases/*.json'):
    for it in json.load(open(f, encoding='utf-8')).get('d', []):
        p = (it.get('img') or '').split('?')[0]
        if p and not os.path.exists('/downloads/hv2/' + p):
            missing.append((f.split('/')[-1], it.get('id'), p))
cc = json.load(open('/downloads/hv2/data/crop-content.json', encoding='utf-8'))
for k, v in cc.items():
    if not isinstance(v, dict):
        continue
    for e in v.get('entries', []):
        for s in ['img'] + ['img%d' % i for i in range(2, 9)]:
            p = (e.get(s) or '').split('?')[0]
            if p and not os.path.exists('/downloads/hv2/' + p):
                missing.append((k, e.get('id'), s, p))
print('missing refs:', len(missing))
for m in missing[:15]:
    print(' ', m)
