#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يعمّم خانات الصور img2..img8 في صفحة التفاصيل وفي الباني."""
import io, os

ROOT = '/downloads/hv2'
p = os.path.join(ROOT, 'crop.html')
s = io.open(p, encoding='utf-8').read()

# 1) فلتر الصور: اعتبر أي خانة img..img8
old_filter = 'var p=e.img||e.img2||e.img3||e.img4;'
new_filter = 'var p=e.img; if(!p){for(var _i=2;_i<=8;_i++){if(e["img"+_i]){p=e["img"+_i];break;}}}'
if old_filter in s:
    s = s.replace(old_filter, new_filter, 1)
    print('filter patched')

# 2) عرض الصور: استبدل السطور الثابتة بحلقة
old_lines = (
    """(e.img2?'<img class="cc-img" src="'+esc(e.img2)+'" alt="'+esc(e.name_ar||'')+'" loading="lazy" decoding="async">':'')"""
    """\n         +(e.img3?'<img class="cc-img" src="'+esc(e.img3)+'" alt="'+esc(e.name_ar||'')+'" loading="lazy" decoding="async">':'')"""
)
new_lines = (
    """[2,3,4,5,6,7,8].map(function(_i){var _p=e['img'+_i];return _p?'<img class="cc-img" src="'+esc(_p)+'" alt="'+esc(e.name_ar||'')+'" loading="lazy" decoding="async">':'';}).join('')"""
)
if old_lines in s:
    s = s.replace(old_lines, new_lines, 1)
    print('render patched (img2/img3 pair)')
else:
    # جرّب استبدال السطر الرابع منفصلًا
    old4 = """+(e.img4?'<img class="cc-img" src="'+esc(e.img4)+'" alt="'+esc(e.name_ar||'')+'" loading="lazy" decoding="async">':'')"""
    if old4 in s:
        s = s.replace(old4, '', 1)
        print('removed explicit img4 line')
io.open(p, 'w', encoding='utf-8').write(s)
print('crop.html: cc-img blocks =', s.count('cc-img'), '| img loop =', 'img\'+_i' in s)

# 3) الباني: خانات الصور
b = io.open(os.path.join(ROOT, '_build_crop_page.py'), encoding='utf-8').read()
b = b.replace("for _f in ('img', 'img2', 'img3', 'img4'):",
              "for _f in ('img', 'img2', 'img3', 'img4', 'img5', 'img6', 'img7', 'img8'):")
b = b.replace("for _a in ('img2', 'img3', 'img4'):",
              "for _a in ('img2', 'img3', 'img4', 'img5', 'img6', 'img7', 'img8'):")
b = b.replace("for _alt in ('img2', 'img3', 'img4'):",
              "for _alt in ('img2', 'img3', 'img4', 'img5', 'img6', 'img7', 'img8'):")
b = b.replace("for c in (e.get('img'), e.get('img2'), e.get('img3'), e.get('img4')))",
              "for c in [e.get('img')] + [e.get('img%d' % i) for i in range(2, 9)])")
io.open(os.path.join(ROOT, '_build_crop_page.py'), 'w', encoding='utf-8').write(b)
print('builder img refs:', b.count("img8"))
