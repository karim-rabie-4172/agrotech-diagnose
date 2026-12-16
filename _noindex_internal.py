#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Keeps the internal/draft pages out of search engines.

Some of these pages are generated at build time, so a hand-added robots tag is
lost; this runs after the generators and puts it back.
Idempotent.

Usage: python3 _noindex_internal.py [root]
"""
import io
import os
import re
import sys

INTERNAL = [
    'missing-images.html', 'qr.html', 'control.html', 'banned.html',
    'crop-preview.html', 'prev-broccoli.html', 'prev-cauliflower.html',
    'gallery-old.html', 'amrad-list.html', 'stats.html', 'voicetest.html',
    'index-v2.html',
    # مفيش نسخة إنجليزي: الصفحات دي تفضل موجودة باللينك بس مش تتأرشف
    'en/about.html', 'en/camera.html', 'en/index.html', 'en/library.html',
]
TAG = '<meta name="robots" content="noindex,nofollow">'


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else '.'
    touched = 0
    for rel in INTERNAL:
        path = os.path.join(root, rel)
        if not os.path.isfile(path):
            continue
        with io.open(path, encoding='utf-8', errors='ignore') as fh:
            html = fh.read()
        low = html.lower()
        if '</head>' not in low:
            continue
        if 'noindex' in low:
            continue
        if re.search(r'<meta name="robots"[^>]*>', html, re.I):
            html = re.sub(r'<meta name="robots"[^>]*>', TAG, html, count=1, flags=re.I)
            with io.open(path, 'w', encoding='utf-8') as fh:
                fh.write(html)
            touched += 1
            continue
        cut = low.find('</head>')
        html = html[:cut] + TAG + '\n' + html[cut:]
        with io.open(path, 'w', encoding='utf-8') as fh:
            fh.write(html)
        touched += 1
    print('noindex set on %d page(s)' % touched)


if __name__ == '__main__':
    main()
