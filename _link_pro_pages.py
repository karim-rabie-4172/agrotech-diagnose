#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Adds a footer strip linking the four pro pages to every page.

Idempotent: a page that already carries the <!-- pro-links --> marker is skipped.
Only a self-contained <style> + <nav> block is inserted before </body>;
no existing content, link or destination is touched.

Usage: python3 _link_pro_pages.py [root]
"""
import io
import os
import sys

MARK = '<!-- pro-links -->'
SKIP_DIRS = {'.git', '_site', 'node_modules', '_queue', 'preview', 'guide-src', 'scripts'}
LINKS = [('crops-pro.html', 'دليل المحاصيل'),
         ('amrad-pro.html', 'الأمراض والآفات'),
         ('actives-pro.html', 'المواد الفعالة'),
         ('library-pro.html', 'المكتبة')]
LIBRARIES = [('citrus-diseases.html', 'أمراض الموالح'),
             ('grape-diseases.html', 'أمراض العنب'),
             ('mango-diseases.html', 'أمراض المانجو'),
             ('potato-diseases.html', 'أمراض البطاطس'),
             ('wheat-diseases.html', 'أمراض القمح'),
             ('cotton-pests.html', 'آفات القطن')]

STYLE = ('<style>.pro-links{background:#0B2E22;padding:16px}.pro-links-in{max-width:1180px;margin:0 auto;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;align-items:center}.pro-links-t{grid-column:1/-1;text-align:center;color:#C6D8B6;font-weight:900;font-size:13px;margin:0 0 2px}.pro-links a{display:flex;align-items:center;justify-content:center;height:38px;padding:0 12px;border-radius:999px;border:1px solid #DDE8D2;background:#fff;color:#1E4620;font-size:13px;font-weight:900;text-decoration:none;white-space:nowrap;text-align:center}.pro-links a:hover,.pro-links a:focus-visible{background:#E8710A;border-color:#E8710A;color:#fff}.pro-links a[aria-current]{background:#E8710A;border-color:#E8710A;color:#fff}@media(max-width:760px){.pro-links{padding:14px}.pro-links-in{grid-template-columns:1fr 1fr;gap:10px}.pro-links a{height:44px;font-size:13px}}</style>')


def block(prefix, current):
    parts = ['<a href="%s%s"%s>%s</a>' % (prefix, href, ' aria-current="page"' if href == current else '', label)
             for href, label in LINKS]
    libs = ['<a href="%s%s"%s>%s</a>' % (prefix, href, ' aria-current="page"' if href == current else '', label)
            for href, label in LIBRARIES]
    return (MARK + '\n' + STYLE + '\n'
            '<nav class="pro-links" aria-label="روابط سريعة في الفوتر">'
            '<div class="pro-links-in"><span class="pro-links-t">النسخ الاحترافية</span>'
            + ''.join(parts) + '</div>'
            '<div class="pro-links-in pro-links-libs"><span class="pro-links-t">مكتبات الأمراض بالتفصيل</span>'
            + ''.join(libs) + '</div></nav>\n')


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
            if MARK in html or '</body>' not in html.lower():
                continue
            rel = os.path.relpath(path, root).replace(os.sep, '/')
            prefix = '../' * rel.count('/')
            cut = html.lower().rfind('</body>')
            html = html[:cut] + block(prefix, rel.split('/')[-1]) + html[cut:]
            with io.open(path, 'w', encoding='utf-8') as fh:
                fh.write(html)
            touched += 1
    print('pro-page links added on %d page(s)' % touched)


if __name__ == '__main__':
    main()
