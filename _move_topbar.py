#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ينزّل شريط «دليل ٢٠٢٦» البرتقالي من أول الصفحة لآخرها، فوق الفوتر.

Idempotent: الصفحات اللي الشريط مش فوق فيها بتتساب.
Usage: python3 _move_topbar.py [root]
"""
import io
import os
import re
import sys

SKIP_DIRS = {'.git', '_site', 'node_modules', '_queue'}
TB_RE = re.compile(r'\s*<div class="tb">.*?</div></div>\s*', re.S)


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else '.'
    moved = 0
    for dirpath, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in sorted(files):
            if not name.endswith('.html') or name.startswith('_'):
                continue
            path = os.path.join(dirpath, name)
            with io.open(path, encoding='utf-8', errors='ignore') as fh:
                html = fh.read()
            m = TB_RE.search(html)
            if not m:
                continue
            foot_at = html.lower().rfind('<footer')
            if foot_at < 0 or m.start() > foot_at:
                continue
            block = m.group(0).strip()
            html = html[:m.start()] + '\n' + html[m.end():]
            foot_at = html.lower().rfind('<footer')
            html = html[:foot_at] + block + '\n' + html[foot_at:]
            with io.open(path, 'w', encoding='utf-8') as fh:
                fh.write(html)
            moved += 1
    print('top bar moved to the bottom on %d page(s)' % moved)


if __name__ == '__main__':
    main()
