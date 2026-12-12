#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""نسخ مصغّرة للصور الكبيرة (480w و800w) عشان srcset يختار النسخة الصح."""
import json, io, os
from PIL import Image

IW = json.load(io.open('data/img-widths.json', encoding='utf-8'))
CONTENT = json.load(io.open('data/crop-content.json', encoding='utf-8'))

used = set()
for k, cv in CONTENT.items():
    if not isinstance(cv, dict):
        continue
    for e in (cv.get('entries') or []):
        if not isinstance(e, dict):
            continue
        for c in (e.get('img'), e.get('img2'), e.get('img3')):
            p = (c or '').split('?')[0]
            if p and os.path.exists(p):
                used.add(p)
        for g in (e.get('imgs') or []):
            p = ((g.get('src') if isinstance(g, dict) else g) or '').split('?')[0]
            if p and os.path.exists(p):
                used.add(p)

os.makedirs('images/resp', exist_ok=True)
out = {}
made = 0
for p in sorted(used):
    wh = IW.get(p)
    if not wh:
        continue
    w, h = wh
    if w < 900:
        continue
    vs = {}
    for t in (480, 800):
        if t >= w:
            continue
        base = os.path.splitext(p.replace('/', '__'))[0]
        q = 'images/resp/%d-%s.webp' % (t, base)
        if not os.path.exists(q):
            with Image.open(p) as im:
                im = im.convert('RGBA' if im.mode in ('RGBA', 'LA') else 'RGB')
                nh = max(1, round(h * t / float(w)))
                im.resize((t, nh), Image.LANCZOS).save(q, 'WEBP', quality=84, method=4)
            made += 1
        vs[str(t)] = q
    if vs:
        out[p] = vs
json.dump(out, io.open('data/img-variants.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('variants for', len(out), 'images, new files', made)
