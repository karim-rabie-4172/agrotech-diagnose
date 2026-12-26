#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يبني sitemap.xml من صفحات الموقع الحقيقية.

- بيمشي على كل ملفات .html اللي ليها </head> (يعني صفحة كاملة، مش جزء بيتحقن في صفحة تانية)
- بيستثني المجلدات preview/ و guide-src/ و scripts/ والمجلدات المؤقتة
- بيحافظ على lastmod الموجود لأي لينك قديم، واللينكات الجديدة بتاخد تاريخ النهارده
- بيكتب sitemap.xml مرتب + يحدّث تاريخ sitemap-index.xml

Usage: python3 _build_sitemap.py [root]
"""
import io
import os
import re
import sys
from datetime import date

BASE = 'https://karim-rabie-4172.github.io/agrotech-diagnose/'
SKIP_DIRS = {'.git', '_site', 'node_modules', '_queue', 'preview', 'guide-src', 'scripts', 'en'}

# الصفحات الرئيسية بتاخد أولوية أعلى
ROBOTS_BLOCKED = {'image-credits.html', 'voicetest.html'}  # ممنوعة في robots.txt — مينفعش تتحط في الخريطة

INTERNAL = {'missing-images.html', 'qr.html', 'control.html', 'banned.html', 'crop-preview.html',
            'prev-broccoli.html', 'prev-cauliflower.html', 'gallery-old.html', 'amrad-list.html', 'stats.html',
            'voicetest.html', 'index-v2.html'}

MAIN = {'index.html', 'crops.html', 'amrad.html', 'actives.html', 'library.html',
        'products.html', 'search.html', 'camera.html', 'articles.html',
        'weeds.html', 'about.html', 'alerts.html',
        'crops-pro.html', 'amrad-pro.html', 'actives-pro.html', 'library-pro.html'}


def existing():
    """(lastmod, changefreq, priority) لأي لينك موجود بالفعل في sitemap.xml"""
    out = {}
    if not os.path.exists('sitemap.xml'):
        return out
    with io.open('sitemap.xml', encoding='utf-8') as fh:
        xml = fh.read()
    for block in re.findall(r'<url>.*?</url>', xml, re.S):
        loc = re.search(r'<loc>([^<]+)</loc>', block)
        if not loc:
            continue
        path = loc.group(1).replace(BASE, '')
        last = re.search(r'<lastmod>([^<]+)</lastmod>', block)
        freq = re.search(r'<changefreq>([^<]+)</changefreq>', block)
        prio = re.search(r'<priority>([^<]+)</priority>', block)
        out[path] = (last.group(1) if last else None,
                     freq.group(1) if freq else None,
                     prio.group(1) if prio else None)
    return out


def collect(root):
    pages = []
    for dirpath, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for name in sorted(files):
            if not name.endswith('.html') or name.startswith('_'):
                continue
            path = os.path.join(dirpath, name)
            with io.open(path, encoding='utf-8', errors='ignore') as fh:
                html = fh.read()
            if '</head>' not in html.lower():
                continue  # جزء متحقن في صفحة تانية، مش صفحة
            rel = os.path.relpath(path, root).replace(os.sep, '/')
            if rel == 'sitemap.html' or rel in INTERNAL or rel in ROBOTS_BLOCKED:
                continue
            pages.append(rel)
    return pages


def rank(path):
    if path == 'index.html':
        return ('1.0', 'daily')
    if path in MAIN:
        return ('0.9', 'weekly')
    if path.startswith('article-'):
        return ('0.6', 'monthly')
    if path.startswith('en/'):
        return ('0.5', 'monthly')
    return ('0.7', 'weekly')


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else '.'
    # تمريرة السيو على الصفحات المبنية قبل ما نجمع اللينكات
    # (بتصلّح canonical و og:url، بتكتب العناوين والوصف، وبتضيف البيانات المنظمة)
    try:
        import _add_seo
        _add_seo.main()
    except Exception as exc:
        print('seo step skipped:', exc)
    old = existing()
    today = date.today().isoformat()
    pages = collect(root)
    rows = []
    for p in pages:
        last, freq, prio = old.get(p, (None, None, None))
        d_prio, d_freq = rank(p)
        rows.append('<url><loc>%s%s</loc><lastmod>%s</lastmod><changefreq>%s</changefreq><priority>%s</priority></url>'
                    % (BASE, p, last or today, freq or d_freq, prio or d_prio))
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n'
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
           + '\n'.join('  ' + r for r in rows) + '\n</urlset>\n')
    with io.open('sitemap.xml', 'w', encoding='utf-8') as fh:
        fh.write(xml)
    # تاريخ الـ index يتحدّث مع كل بناء
    if os.path.exists('sitemap-index.xml'):
        with io.open('sitemap-index.xml', encoding='utf-8') as fh:
            idx = fh.read()
        idx = re.sub(r'(<loc>[^<]*sitemap\.xml</loc><lastmod>)[^<]*(</lastmod>)', r'\g<1>%s\2' % today, idx)
        idx = re.sub(r'(<loc>[^<]*sitemap-images\.xml</loc><lastmod>)[^<]*(</lastmod>)', r'\g<1>%s\2' % today, idx)
        with io.open('sitemap-index.xml', 'w', encoding='utf-8') as fh:
            fh.write(idx)
    print('sitemap.xml: %d urls' % len(rows))


if __name__ == '__main__':
    main()
