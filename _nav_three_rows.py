#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""شريط تنقل علوي في تلات صفوف، بنفس شكل هيدر الرئيسية، على كل صفحات الموقع.

الصف الأول: الرئيسية، المحاصيل، الأمراض.
الصفين التاني والتالت: باقي الأقسام موزّعة بالتساوي (٣ + ٢).

الشريط القديم (nav.nv أو nav.hd-nav) بيتحوّل لـ nav.nv3 في نفس مكانه،
والاستايل بتاعه في search-glass.css. الرئيسية (index.html) ليها هيدر مختلف
ومش بنلمسه.

Idempotent: الصفحات اللي فيها nv3 خلاص بتتساب.

Usage: python3 _nav_three_rows.py [root]
"""
import io
import os
import re
import sys

MAIN = {'index.html', 'crops.html', 'amrad.html'}
SKIP = {'index.html'}
SKIP_DIRS = {'.git', '_site', 'node_modules', '_queue', 'en', 'preview', 'guide-src', 'scripts'}
NAV_RE = re.compile(r'<nav class="(?:nv|hd-nav|nv3)"[^>]*>.*?</nav>', re.S)
A_RE = re.compile(r'<a\b[^>]*>.*?</a>', re.S)


def href_of(a):
    m = re.search(r'href="([^"]*)"', a)
    return (m.group(1) if m else '').split('#')[0]


def build(anchors):
    main = [a for a in anchors if href_of(a) in MAIN]
    rest = [a for a in anchors if href_of(a) not in MAIN]
    if len(main) < 3 or not rest:
        return None
    half = (len(rest) + 1) // 2
    rows = [main, rest[:half], rest[half:]]
    out = ['<nav class="nv3" aria-label="أقسام الموقع">']
    for row in rows:
        if not row:
            continue
        out.append('  <div class="nv3-r" style="--n:%d">' % len(row))
        for a in row:
            out.append('    ' + re.sub(r'\s+', ' ', a.strip()))
        out.append('  </div>')
    out.append('</nav>')
    return '\n'.join(out)


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else '.'
    touched = 0
    for dirpath, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in sorted(files):
            if not name.endswith('.html') or name.startswith('_') or name in SKIP:
                continue
            path = os.path.join(dirpath, name)
            with io.open(path, encoding='utf-8', errors='ignore') as fh:
                html = fh.read()
            m = NAV_RE.search(html)
            if not m:
                continue
            anchors = A_RE.findall(m.group(0))
            new = build(anchors)
            if not new or new == m.group(0):
                continue
            html = html[:m.start()] + new + html[m.end():]
            with io.open(path, 'w', encoding='utf-8') as fh:
                fh.write(html)
            touched += 1
    print('nav3 written on %d page(s)' % touched)


if __name__ == '__main__':
    main()
