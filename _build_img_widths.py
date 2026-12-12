#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يبني data/img-widths.json: عرض وطول كل صورة في مجلد images (من الملفات نفسها)."""
import json, io, os
from PIL import Image

out = {}
for root, dirs, files in os.walk('images'):
    for f in files:
        if not f.lower().endswith(('.webp', '.jpg', '.jpeg', '.png', '.gif', '.avif')):
            continue
        p = os.path.join(root, f).replace(os.sep, '/')
        try:
            with Image.open(p) as im:
                w, h = im.size
        except Exception:
            continue
        out[p] = [w, h]
json.dump(out, io.open('data/img-widths.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('images indexed:', len(out))
