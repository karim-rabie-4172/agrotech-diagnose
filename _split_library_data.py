#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ينقل البيانات الكبيرة اللي جوه library-diseases.html لملف خارجي.

Idempotent.
Usage: python3 _split_library_data.py [root]
"""
import io
import os
import re
import sys

PAGES = [('library-diseases.html', 'data/library-diseases.js'),
         ('search.html', 'data/search-data.js'),
         ('photos.html', 'data/photos-data.js')]


def split(root, page_rel, out_rel):
    page = os.path.join(root, page_rel)
    src_tag = '<script src="%s?v=1"></script>' % out_rel
    if not os.path.exists(page):
        print('no', page_rel); return
    html = io.open(page, encoding='utf-8').read()
    if src_tag in html:
        print(page_rel, 'already external'); return
    best = None
    for m in re.finditer(r'<script(?![^>]*\bsrc=)[^>]*>', html):
        end = html.find('</script>', m.end())
        if end < 0: continue
        size = end - m.end()
        if not best or size > best[0]:
            best = (size, m.start(), m.end(), end)
    if not best or best[0] < 200000:
        print(page_rel, 'nothing big enough'); return
    size, start, body_start, end = best
    body = html[body_start:end]
    os.makedirs(os.path.join(root, 'data'), exist_ok=True)
    io.open(os.path.join(root, out_rel), 'w', encoding='utf-8').write(body)
    html = html[:start] + src_tag + html[end + len('</script>'):]
    io.open(page, 'w', encoding='utf-8').write(html)
    print('%s: moved %.0f KB to %s' % (page_rel, size / 1024, out_rel))


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else '.'
    os.makedirs(os.path.join(root, 'data'), exist_ok=True)
    for page_rel, out_rel in PAGES:
        split(root, page_rel, out_rel)


if __name__ == '__main__':
    main()
