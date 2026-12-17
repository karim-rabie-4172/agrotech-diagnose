#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""srcset لكل صور صفحات المحاصيل وصفحة photos (360/480/640 + الأصل).

Idempotent.
Usage: python3 _add_srcset.py [root]
"""
import glob
import io
import os
import re
import sys

from PIL import Image

MIN = 25_000
W360 = 360
W480 = 480
W640 = 640
SIZES = '(max-width:699px) 92vw, 430px'


def make_var(p, width, quality=70):
    base = os.path.splitext(p)[0]
    out = '%s-%d.webp' % (base, width)
    if os.path.exists(out):
        return out
    try:
        with Image.open(p) as im:
            im = im.convert('RGB')
            w, h = im.size
            if w <= width:
                return None
            im.resize((width, max(1, round(h * width / float(w)))), Image.LANCZOS).save(
                out, 'WEBP', quality=quality, method=6)
        return out
    except Exception:
        return None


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
            src = re.search(r'src="([^"]+)"', tag)
            if not src:
                return tag
            p = src.group(1)
            if p.startswith('http') or p.startswith('data:') or not os.path.exists(p):
                return tag
            if os.path.getsize(p) <= MIN:
                return tag
            try:
                with Image.open(p) as im:
                    w, h = im.size
            except Exception:
                return tag
            if w <= W360:
                return tag
            parts = []
            for width, q in ((W640, 72), (W480, 70), (W360, 68)):
                v = make_var(p, width, q)
                if v:
                    if not os.path.exists(v):
                        made += 1
                    parts.append('%s %dw' % (v, width))
            if not parts:
                return tag
            ss = ', '.join(parts + ['%s %dw' % (p, w)])
            new = re.sub(r'\s+srcset="[^"]*"', '', tag)
            new = re.sub(r'\s+sizes="[^"]*"', '', new)
            tagged += 1
            return new[:-1].rstrip() + ' srcset="%s" sizes="%s">' % (ss, SIZES)

        s = re.sub(r'<img\b[^>]*>', repl, s)
        if s != orig:
            io.open(page, 'w', encoding='utf-8').write(s)
    print('variants created: %d | images tagged: %d' % (made, tagged))


if __name__ == '__main__':
    main()
