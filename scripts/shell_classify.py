# -*- coding: utf-8 -*-
"""Classify every .html in the repo by which SITE header/footer it carries.
In-page blocks (t-cats-head filters, nav-links rows, nav2 prev/next) are NOT site headers."""
import re, glob, os, collections, json, sys

def site_header_kind(s):
    if '<header class="hd"' in s: return 'NEW'
    if re.search(r'<header[^>]*class="[^"]*t-head', s): return 'H1_t-head'
    if re.search(r'<div[^>]*class="wrap nav"', s): return 'H2_wrap-nav'
    if re.search(r'<header', s):
        m = re.search(r'<header[^>]*class="([^"]*)"', s)
        return 'H3_other:' + (m.group(1)[:30] if m else 'noclass')
    return 'H0_none'

def footer_kind(s):
    if '<footer class="ft"' in s: return 'NEW'
    if re.search(r'<footer', s): return 'OLD'
    return 'NONE'

files = sorted(f for f in glob.glob('*.html') if not os.path.basename(f).startswith('preview-'))
h = collections.Counter(); f = collections.Counter(); detail = collections.defaultdict(list)
for p in files:
    s = open(p, encoding='utf-8', errors='ignore').read()
    hk = site_header_kind(s); fk = footer_kind(s)
    h[hk] += 1; f[fk] += 1
    detail[hk].append(p)
print('files scanned:', len(files))
print('HEADER:', dict(h.most_common()))
print('FOOTER:', dict(f.most_common()))
json.dump({k: v for k, v in detail.items()}, open('/tmp/shell_classify.json', 'w'), ensure_ascii=False)
for k in h:
    if k.startswith('H3'):
        print(' sample', k, detail[k][:5])
