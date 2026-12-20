# -*- coding: utf-8 -*-
"""Point each page's hero at a photo from that page's own content."""
import glob, re, os, sys

SKIP = ('brand/', 'logo', 'icon', 'splash', 'placeholder', 'hero-home', 'heroes-sec/', 'images/heroes/')
TYPES = ['disease-*.html', 'group-*.html', 'article-*.html', 'weeds-*.html']

def pick_image(h):
    body = h[h.find('<body'):] if '<body' in h else h
    # drop the hero block itself
    body = re.sub(r'<section class="ph-hero.*?</section>', '', body, flags=re.S)
    body = re.sub(r'<section class="aghero.*?</section>', '', body, flags=re.S)
    for m in re.finditer(r'<img\b[^>]*>', body):
        tag = m.group(0)
        src = re.search(r'src="([^"]+)"', tag)
        if not src: continue
        s = src.group(1)
        if any(k in s for k in SKIP): continue
        w = re.search(r'width="(\d+)"', tag)
        if w and int(w.group(1)) < 400: continue
        if not s.startswith('images/'): continue
        return s
    return None

changed = 0; noimg = 0; per = {}
for pat in TYPES:
    for f in sorted(glob.glob(pat)):
        h = open(f, encoding='utf-8', errors='ignore').read()
        if '<html' not in h: continue
        m = re.search(r'(<section class="ph-hero[^>]*style=["\'][^"\']*url\([\'"]?)([^\'")]+)([\'"]?\))', h)
        if not m:
            continue
        img = pick_image(h)
        if not img or img == m.group(2):
            noimg += 1; continue
        h = h[:m.start(2)] + img + h[m.end(2):]
        open(f, 'w', encoding='utf-8').write(h)
        changed += 1
        per.setdefault(pat.split('-')[0], set()).add(img)
print('changed', changed, 'kept', noimg)
for k, v in per.items(): print(' ', k, 'distinct now', len(v))
