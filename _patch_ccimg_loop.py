#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يستبدل سطري img2/img3 في crop.html بحلقة img2..img8."""
import io

P = '/downloads/hv2/crop.html'
s = io.open(P, encoding='utf-8').read()
old = """        +(e.img2?'<img class="cc-img" src="'+esc(e.img2)+'" alt="'+esc(e.name_ar||'')+'" loading="lazy" decoding="async">':'')
        +(e.img3?'<img class="cc-img" src="'+esc(e.img3)+'" alt="'+esc(e.name_ar||'')+'" loading="lazy" decoding="async">':'')"""
new = """        +[2,3,4,5,6,7,8].map(function(_i){var _p=e['img'+_i];return _p?'<img class="cc-img" src="'+esc(_p)+'" alt="'+esc(e.name_ar||'')+'" loading="lazy" decoding="async">':'';}).join('')"""
if old not in s:
    print('PATTERN NOT FOUND')
else:
    s = s.replace(old, new, 1)
    io.open(P, 'w', encoding='utf-8').write(s)
    print('loop inserted; img refs:', s.count("img'+_i"), '| filter:', 'for(var _i=2;_i<=8;_i++)' in s)
