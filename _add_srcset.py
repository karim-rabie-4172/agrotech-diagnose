#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""srcset للصور الكبيرة في صفحات المحاصيل وصفحة photos.

Idempotent.
Usage: python3 _add_srcset.py [root]
"""
import glob
import io
import os
import re
import sys

from PIL import Image

MIN = 80_000
SMALL_W = 480
MID_W = 640
SIZES = '(max-width:699px) 92vw, 430px'


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else '.'
    os.chdir(root)
    pages = sorted(glob.glob('crop-*.html')) + ['photos.html']
    made = tagged = 0
    for page in pages:
        if not os.path.exists(page):
            continue
        s = io.open(page, encoding='utf-8', errors='ignore').read()
        orig = s

        def repl(m):
            nonlocal made, tagged
            tag = m.group(0)
            if 'srcset=' in tag:
                return tag
            src = re.search(r'src="([^"]+)"', tag)
            if not src:
                return tag
            p = src.group(1)
            if p.startswith('http') or p.startswith('data:') or not os.path.exists(p):
                return tag
            if os.path.getsize(p) <= MIN:
                return tag
            base, ext = os.path.splitext(p)
            small = base + '-480.webp'
            if not os.path.exists(small):
                try:
                    im = Image.open(p).convert('RGB')
                    w, h = im.size
                    if w <= SMALL_W:
                        return tag
                    im = im.resize((SMALL_W, round(h * SMALL_W / w)), Image.LANCZOS)
                    im.save(small, 'WEBP', quality=70, method=6)
                    made += 1
                except Exception:
                    return tag
            tagged += 1
            mid = base + '-640.webp'
            if not os.path.exists(mid):
                try:
                    im = Image.open(p).convert('RGB')
                    w, h = im.size
                    if w > MID_W:
                        im.resize((MID_W, round(h * MID_W / w)), Image.LANCZOS).save(mid, 'WEBP', quality=72, method=6)
                        made += 1
                except Exception:
                    mid = None
            if mid and os.path.exists(mid):
                add = ' srcset="%s 900w, %s 640w, %s 480w" sizes="%s"' % (p, mid, small, SIZES)
            else:
                add = ' srcset="%s 900w, %s 480w" sizes="%s"' % (p, small, SIZES)
            return tag[:-1] + add + '>'

        s = re.sub(r'<img\b[^>]*>', repl, s)
        if s != orig:
            io.open(page, 'w', encoding='utf-8').write(s)
    print('variants created: %d | images tagged: %d' % (made, tagged))


if __name__ == '__main__':
    main()
