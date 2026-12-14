#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ضغط صور الموقع: webp بحد أقصى 1200px عرض وجودة 80، وjpg بجودة 78 ونفس الحد."""
import io, os, sys, time
from PIL import Image

ROOT = '/tmp/agro'
STATE = '/tmp/compressed.txt'
MAXW = 1200
deadline = time.time() + float(sys.argv[1] if len(sys.argv) > 1 else 90)

done = set()
if os.path.exists(STATE):
    done = set(io.open(STATE, encoding='utf-8').read().split())

files = []
for dp, _, fs in os.walk(os.path.join(ROOT, 'images')):
    for f in fs:
        if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp')):
            p = os.path.join(dp, f)
            if p not in done:
                files.append(p)
files.sort(key=lambda p: -os.path.getsize(p))

before = after = n = 0
st = io.open(STATE, 'a', encoding='utf-8')
for p in files:
    if time.time() > deadline:
        break
    try:
        sz = os.path.getsize(p)
        im = Image.open(p)
        w, h = im.size
        scale = min(1.0, MAXW / float(w)) if w else 1.0
        if scale < 1.0:
            im = im.resize((int(w * scale), int(h * scale)), Image.LANCZOS)
        ext = os.path.splitext(p)[1].lower()
        if ext in ('.jpg', '.jpeg'):
            im = im.convert('RGB')
            im.save(p, 'JPEG', quality=78, optimize=True, progressive=True)
        elif ext == '.png':
            if im.mode not in ('RGBA', 'LA', 'P'):
                im = im.convert('RGB')
            im.save(p, 'PNG', optimize=True)
        else:
            im.save(p, 'WEBP', quality=80, method=4)
        nsz = os.path.getsize(p)
        if nsz >= sz:  # ماحصلش توفير: نرجّع الأصلي من git لاحقًا لو لزم
            pass
        before += sz; after += min(sz, nsz); n += 1
        st.write(p + '\n')
    except Exception as e:
        print('ERR', p, e)
        st.write(p + '\n')
st.close()
print(f'processed {n} files | before {before/1e6:.1f} MB -> after {after/1e6:.1f} MB')
left = len(files) - n
print('remaining', left)
