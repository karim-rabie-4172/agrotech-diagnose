#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يحط أي ملف صورة موجود على الديسك ومش مستخدم في أي كارت (خانات img..img8) في أول خانة فاضية."""
import glob, json, os

ROOT = '/downloads/hv2'
P = ROOT + '/data/crop-content.json'
cc = json.load(open(P, encoding='utf-8'))

used = set()
for crop, v in cc.items():
    if not isinstance(v, dict):
        continue
    for e in (v.get('entries') or []):
        for k in ['img'] + ['img%d' % i for i in range(2, 9)]:
            p = (e.get(k) or '').split('?')[0]
            if p:
                used.add(os.path.normpath(p))

# ملفات الكروت في مجلدات المحاصيل
cands = []
for pat in ('images/disease-crops/*.jpg', 'images/disease-crops/*.webp', 'images/disease-crops/*.png',
            'images/*/*.jpg', 'images/*/*.webp', 'images/*/*.png'):
    cands.extend(glob.glob(ROOT + '/' + pat))

orphans = []
for f in cands:
    rel = os.path.relpath(f, ROOT)
    if os.path.normpath(rel) in used:
        continue
    orphans.append(rel)
print('orphans found:', len(orphans))
for o in sorted(orphans):
    print('  ', o)
json.dump(sorted(orphans), open('/tmp/orphans.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
