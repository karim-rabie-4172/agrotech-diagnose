#!/usr/bin/env python3
"""Point every canonical link at the clean URL instead of the .html URL.

Cloudflare Pages answers /page.html with a 308 to /page, so a canonical that
names the .html URL always points at a redirect. This rewrites only the
canonical link tag; nothing else in the page changes.
"""
import os
import re
import sys
import xml.etree.ElementTree as ET

HOST = 'https://agrotech-diagnose.pages.dev/'
NS = '{http://www.sitemaps.org/schemas/sitemap/0.9}'

pages = []
for loc in ET.parse('sitemap.xml').getroot().iter(NS + 'loc'):
    path = loc.text.strip()[len(HOST):]
    pages.append('index.html' if path == '' else path + '.html')

tag_re = re.compile(r'<link[^>]*rel=["\']canonical["\'][^>]*>', re.I)
href_re = re.compile(r'href=["\']([^"\']*)["\']', re.I)

changed = skipped = problems = 0
for fn in pages:
    if not os.path.exists(fn):
        problems += 1
        print('MISSING', fn)
        continue
    html = open(fn, encoding='utf-8').read()
    m = tag_re.search(html)
    if not m:
        problems += 1
        print('NO CANONICAL', fn)
        continue
    tag = m.group(0)
    hm = href_re.search(tag)
    if not hm:
        problems += 1
        print('NO HREF', fn)
        continue
    href = hm.group(1)
    if href.startswith(HOST):
        target = href[len(HOST):]
    elif href.startswith('/'):
        target = href[1:]
    elif '://' in href:
        skipped += 1
        continue
    else:
        target = href
    if not target.endswith('.html'):
        skipped += 1
        continue
    if html.count(tag) != 1:
        problems += 1
        print('MULTIPLE TAGS', fn)
        continue
    new_tag = tag[:hm.start(1)] + HOST + target[:-5] + tag[hm.end(1):]
    open(fn, 'w', encoding='utf-8').write(html.replace(tag, new_tag, 1))
    changed += 1

print('changed=%d skipped=%d problems=%d' % (changed, skipped, problems))
sys.exit(1 if problems else 0)
