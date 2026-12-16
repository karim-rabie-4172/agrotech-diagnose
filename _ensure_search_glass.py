#!/usr/bin/env python3
"""Link search-glass.css into every page so the frosted search bar and the
no-clip rule reach the whole site. Idempotent: pages that already link it are
skipped. Only a <link> tag is inserted before </head>; no content changes.

Usage: python3 _ensure_search_glass.py [root]
"""
import os
import sys

MARK = 'search-glass.css'
TAG = '<link rel="stylesheet" href="{href}search-glass.css?v=1">'
SKIP_DIRS = {'.git', '_site', 'node_modules', '_queue'}


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else '.'
    touched = 0
    for dirpath, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in files:
            if not name.endswith('.html') or name.startswith('_'):
                continue
            path = os.path.join(dirpath, name)
            rel = os.path.relpath(path, root)
            href = '../' * rel.count(os.sep)
            with open(path, encoding='utf-8', errors='ignore') as fh:
                html = fh.read()
            if MARK in html:
                continue
            cut = html.lower().rfind('</head>')
            if cut < 0:
                continue
            html = html[:cut] + TAG.format(href=href) + '\n' + html[cut:]
            with open(path, 'w', encoding='utf-8') as fh:
                fh.write(html)
            touched += 1
    print('search-glass.css linked on %d page(s)' % touched)


if __name__ == '__main__':
    main()
