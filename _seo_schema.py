#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بيانات منظمة (JSON-LD) للصفحات اللي ناقصها.

- Article لصفحات المحتوى (مرض، حشيشة، مجموعة، مقال، دليل).
- CollectionPage لصفحات المعارض والفهارس.
- BreadcrumbList لكل صفحة ناقصها، من نفس تسلسل الموقع.
مش بيلمس أي صفحات ليها JSON-LD بالفعل، ولا بيغيّر أي محتوى ظاهر.
Idempotent.
Usage: python3 _seo_schema.py [root]
"""
import glob
import io
import json
import os
import re
import sys

BASE = 'https://karim-rabie-4172.github.io/agrotech-diagnose/'
ORG = {'@type': 'Organization', 'name': 'اجرو تيك جروب',
       'logo': {'@type': 'ImageObject', 'url': BASE + 'icons/agrotech-180-2026.png'}}
AUTHOR = {'@type': 'Person', 'name': 'م. كريم ربيع', 'jobTitle': 'مهندس مكافحة آفات'}
MARK = '<!--seo-ld-auto-->'

COLLECTION = ('gallery', 'photos', 'crops', 'diseases', 'amrad', 'weeds', 'library', 'shop',
              'irac', 'frac', 'hrac', 'videos', 'books', 'guide', 'tools')


def head_of(s):
    t = re.search(r'<title>(.*?)</title>', s, re.S)
    d = re.search(r'<meta name="description" content="([^"]*)"', s)
    return (t.group(1).strip() if t else ''), (d.group(1).strip() if d else '')


def esc(o):
    return json.dumps(o, ensure_ascii=False, separators=(',', ':'))


def crumbs(path, title):
    """تسلسل التصفح: الرئيسية > القسم > الصفحة."""
    base = [{'@type': 'ListItem', 'position': 1, 'name': 'الرئيسية', 'item': BASE}]
    if path.startswith('crop-'):
        base.append({'@type': 'ListItem', 'position': 2, 'name': 'دليل المحاصيل', 'item': BASE + 'crops.html'})
        base.append({'@type': 'ListItem', 'position': 3, 'name': title.split('|')[0].split('—')[0].strip(), 'item': BASE + path})
    elif path.startswith('disease-'):
        base.append({'@type': 'ListItem', 'position': 2, 'name': 'أمراض المحاصيل', 'item': BASE + 'amrad.html'})
        base.append({'@type': 'ListItem', 'position': 3, 'name': title.split(':')[0].split('—')[0].strip(), 'item': BASE + path})
    elif path.startswith('weed-'):
        base.append({'@type': 'ListItem', 'position': 2, 'name': 'الحشائش', 'item': BASE + 'weeds.html'})
        base.append({'@type': 'ListItem', 'position': 3, 'name': title.split(':')[0].split('—')[0].strip(), 'item': BASE + path})
    elif path.startswith('group-frac'):
        base.append({'@type': 'ListItem', 'position': 2, 'name': 'مجاميع FRAC', 'item': BASE + 'frac.html'})
        base.append({'@type': 'ListItem', 'position': 3, 'name': title.split(':')[0].split('|')[0].strip(), 'item': BASE + path})
    elif path.startswith('group-irac'):
        base.append({'@type': 'ListItem', 'position': 2, 'name': 'مجاميع IRAC', 'item': BASE + 'irac.html'})
        base.append({'@type': 'ListItem', 'position': 3, 'name': title.split(':')[0].split('|')[0].strip(), 'item': BASE + path})
    elif path.startswith('group-hrac'):
        base.append({'@type': 'ListItem', 'position': 2, 'name': 'مجاميع HRAC', 'item': BASE + 'hrac.html'})
        base.append({'@type': 'ListItem', 'position': 3, 'name': title.split(':')[0].split('|')[0].strip(), 'item': BASE + path})
    elif path.startswith('gallery-') or path.startswith('photos-'):
        base.append({'@type': 'ListItem', 'position': 2, 'name': 'معرض الصور', 'item': BASE + 'gallery.html'})
        base.append({'@type': 'ListItem', 'position': 3, 'name': title.split('—')[0].split('|')[0].strip(), 'item': BASE + path})
    elif path.startswith('article-'):
        base.append({'@type': 'ListItem', 'position': 2, 'name': 'المقالات', 'item': BASE + 'articles.html'})
        base.append({'@type': 'ListItem', 'position': 3, 'name': title.split('—')[0].split('|')[0].strip(), 'item': BASE + path})
    else:
        base.append({'@type': 'ListItem', 'position': 2, 'name': title.split('—')[0].split('|')[0].strip() or path, 'item': BASE + path})
    return {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': base}


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else '.'
    os.chdir(root)
    added = crumbs_only = 0
    for path in sorted(glob.glob('*.html')):
        if path.startswith('_'):
            continue
        s = io.open(path, encoding='utf-8', errors='ignore').read()
        if '<head' not in s.lower() or 'name="robots" content="noindex' in s:
            continue
        title, desc = head_of(s)
        if not title:
            continue
        blocks = []
        has_ld = 'application/ld+json' in s
        has_crumb = '"BreadcrumbList"' in s
        if not has_crumb:
            blocks.append(crumbs(path, title))
        if not has_ld:
            fam = re.sub(r'-.*', '', path)
            typ = 'CollectionPage' if fam in COLLECTION else 'Article'
            node = {'@context': 'https://schema.org', '@type': typ,
                    'headline': title, 'name': title, 'description': desc,
                    'url': BASE + path, 'inLanguage': 'ar',
                    'author': AUTHOR, 'publisher': ORG,
                    'isPartOf': {'@id': BASE + '#website'}}
            if typ == 'Article':
                node['image'] = BASE + 'icons/brand/og-image.jpg'
            blocks.insert(0, node)
        if not blocks:
            continue
        payload = MARK + ''.join('<script type="application/ld+json">%s</script>' % esc(b) for b in blocks)
        s = s.replace('</head>', payload + '\n</head>', 1)
        io.open(path, 'w', encoding='utf-8').write(s)
        if has_ld:
            crumbs_only += 1
        else:
            added += 1
    print('schema pages:', added, '| breadcrumb only:', crumbs_only)


if __name__ == '__main__':
    main()
