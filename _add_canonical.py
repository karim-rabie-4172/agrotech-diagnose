#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ensures every page has a canonical link.

- a page listed in DUPES points at its original
- every other page points at itself, correcting a canonical inherited
  from a generator template
Idempotent: pages already pointing at the right target are left alone.

Usage: python3 _add_canonical.py [root]
"""
import io
import os
import re
import sys

BASE = 'https://karim-rabie-4172.github.io/agrotech-diagnose/'
SKIP_DIRS = {'.git', '_site', 'node_modules', '_queue'}

# الصفحة المكررة -> الأصل
DUPES = {
    'diseases-2.html': 'diseases.html',
    'diseases-3.html': 'diseases.html',
    'about-ref.html': 'about.html',
    'prev-broccoli.html': 'crop-broccoli.html',
    'prev-cauliflower.html': 'crop-cauliflower.html',
    'book2026.html': 'products.html',
    'gallery-old.html': 'gallery.html',
    'crop-preview.html': 'crop.html',
    'diseases-index-images.html': 'diseases-index.html',
    'index-v2.html': 'index.html',
}


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else '.'
    added = 0
    for dirpath, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in sorted(files):
            if not name.endswith('.html') or name.startswith('_'):
                continue
            path = os.path.join(dirpath, name)
            with io.open(path, encoding='utf-8', errors='ignore') as fh:
                html = fh.read()
            if '</head>' not in html.lower():
                continue
            rel = os.path.relpath(path, root).replace(os.sep, '/')
            has = 'rel="canonical"' in html
            target = DUPES.get(rel, rel)
            tag = '<link rel="canonical" href="%s%s">' % (BASE, target)
            if has:
                # الصفحات المولّدة بتورّث canonical من القالب، فبنصحّحه مش بنسيبه
                cur = re.search(r'<link rel="canonical" href="([^"]*)">', html)
                if cur and cur.group(1) == '%s%s' % (BASE, target):
                    continue
                html = re.sub(r'<link rel="canonical" href="[^"]*">', tag, html, count=1)
                with io.open(path, 'w', encoding='utf-8') as fh:
                    fh.write(html)
                added += 1
                continue
            cut = html.lower().rfind('</head>')
            html = html[:cut] + tag + '\n' + html[cut:]
            with io.open(path, 'w', encoding='utf-8') as fh:
                fh.write(html)
            added += 1
    print('canonical added on %d page(s)' % added)


if __name__ == '__main__':
    main()
