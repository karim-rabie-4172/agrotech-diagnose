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

STYLE = ('<style>.pro-links{background:#0B2E22;padding:14px 16px}'
         '.pro-links-in{max-width:1180px;margin:0 auto;display:flex;flex-wrap:wrap;align-items:center;'
         'justify-content:center;gap:8px 10px}'
         '.pro-links-t{color:#C6D8B6;font-weight:900;font-size:13px}'
         '.pro-links a{display:inline-flex;align-items:center;height:30px;padding:0 13px;border-radius:999px;'
         'border:1px solid rgba(255,255,255,.28);background:rgba(255,255,255,.10);color:#fff;'
         'font-size:12.5px;font-weight:800;text-decoration:none;white-space:nowrap}'
         '.pro-links a:hover,.pro-links a:focus-visible{background:#E8710A;border-color:#E8710A;color:#fff}'
         '.pro-links a[aria-current]{background:#E8710A;border-color:#E8710A}'
         '@media(max-width:600px){.pro-links{padding:12px}.pro-links a{height:28px;padding:0 11px;font-size:11.5px}}'
         '</style>')


def block(prefix, current):
    parts = ['<a href="%s%s"%s>%s</a>' % (prefix, href, ' aria-current="page"' if href == current else '', label)
             for href, label in LINKS]
    return (MARK + '\n' + STYLE + '\n'
            '<nav class="pro-links" aria-label="النسخ الاحترافية">'
            '<div class="pro-links-in"><span class="pro-links-t">النسخ الاحترافية</span>'
            + ''.join(parts) + '</div></nav>\n')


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
