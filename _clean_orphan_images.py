# -*- coding: utf-8 -*-
"""يشيل صور غير مستخدمة من images/amrad (اللي اتشالت من الكروت)."""
import glob, json, os

used = set()
for f in glob.glob('data/amrad/*.json'):
    try:
        d = json.load(open(f, encoding='utf-8'))
    except Exception:
        continue
    if isinstance(d, list):
        for c in d:
            for im in (c.get('images') or []):
                used.add(os.path.basename(im))

prefixes = ('cucumber-cucumber', 'onion-onion', 'pepper-pepper', 'mango-mango',
            'strawberry-strawberry', 'sugarbeet-sugarbeet', 'potato-potato', 'tomato-tomato')
orphans = []
for p in glob.glob('images/amrad/*.webp'):
    b = os.path.basename(p)
    if b in used:
        continue
    if any(b.startswith(x) for x in prefixes):
        orphans.append(p)
print('orphans:', len(orphans))
for p in orphans:
    print('  rm', p)
    os.remove(p)
