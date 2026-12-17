#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يزوّد خانة رابعة للصور (img4) في كروت صفحات المحاصيل + ينقل الصور اليتيمة."""
import io, json, os, re

ROOT = '/downloads/hv2'

# 1) crop.html: اعرض الصورة الرابعة في صفحة التفاصيل
p = os.path.join(ROOT, 'crop.html')
s = io.open(p, encoding='utf-8').read()
n0 = s.count('img4')
s = s.replace('var p=e.img||e.img2||e.img3;', 'var p=e.img||e.img2||e.img3||e.img4;')
old = ("""(e.img3?'<img class="cc-img" src="'+esc(e.img3)+'" alt="'+esc(e.name_ar||'')+'" loading="lazy" decoding="async">':'')""")
new = old + ("""
         +(e.img4?'<img class="cc-img" src="'+esc(e.img4)+'" alt="'+esc(e.name_ar||'')+'" loading="lazy" decoding="async">':'')""")
if old in s and 'e.img4?\'<img class="cc-img"' not in s:
    s = s.replace(old, new, 1)
io.open(p, 'w', encoding='utf-8').write(s)
print('crop.html img4 refs:', s.count('img4'), '(was %d)' % n0)

# 2) _build_crop_page.py: خانات الصور الرابعة في الفحص والـ fallback
p = os.path.join(ROOT, '_build_crop_page.py')
b = io.open(p, encoding='utf-8').read()
b = b.replace("for _f in ('img', 'img2', 'img3'):", "for _f in ('img', 'img2', 'img3', 'img4'):")
b = b.replace("for _a in ('img2', 'img3'):", "for _a in ('img2', 'img3', 'img4'):")
b = b.replace("for _alt in ('img2', 'img3'):", "for _alt in ('img2', 'img3', 'img4'):")
b = b.replace("for c in (e.get('img'), e.get('img2'), e.get('img3')))",
              "for c in (e.get('img'), e.get('img2'), e.get('img3'), e.get('img4')))")
io.open(p, 'w', encoding='utf-8').write(b)
print('_build_crop_page.py img4 refs:', b.count('img4'))
