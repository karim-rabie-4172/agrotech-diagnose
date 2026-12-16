#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Google Analytics (gtag) في <head> كل صفحة كاملة.

Idempotent: الصفحات اللي فيها التاج بتتساب.
Usage: python3 _add_ga.py [root]
"""
import io
import os
import sys

ID = 'G-J0T9DHT8CJ'
SNIP = ('<script async src="https://www.googletagmanager.com/gtag/js?id=%s"></script>\n'
        '<script>\n'
        '  window.dataLayer = window.dataLayer || [];\n'
        '  function gtag(){dataLayer.push(arguments);}\n'
        '  gtag(\'js\', new Date());\n'
        '  gtag(\'config\', \'%s\');\n'
        '</script>\n' % (ID, ID))
SKIP_DIRS = {'.git', '_site', 'node_modules', '_queue'}


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else '.'
    touched = 0
    for dirpath, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in sorted(files):
            if not name.endswith('.html') or name.startswith('_'):
                continue
            path = os.path.join(dirpath, name)
            with io.open(path, encoding='utf-8', errors='ignore') as fh:
                html = fh.read()
            if ID in html:
                continue
            low = html.lower()
            cut = low.rfind('</head>')
            if cut < 0:
                continue
            html = html[:cut] + SNIP + html[cut:]
            with io.open(path, 'w', encoding='utf-8') as fh:
                fh.write(html)
            touched += 1
    print('ga tag added on %d page(s)' % touched)


if __name__ == '__main__':
    main()
