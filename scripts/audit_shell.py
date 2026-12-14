# -*- coding: utf-8 -*-
"""Publish gate: 0 pages with an old site header, 0 broken internal links."""
import re, glob, os, collections
PREFIX = '/agrotech-diagnose/'
bad_hdr = []; broken = collections.defaultdict(list); checked = 0; pages = 0
for p in sorted(f for f in glob.glob('*.html') if not os.path.basename(f).startswith(('preview-', '_'))):
    s = open(p, encoding='utf-8', errors='ignore').read()
    if '<body' not in s or p.startswith('ghersa'): continue
    pages += 1
    if '<header class="hd"' not in s:
        b = re.search(r'<body[^>]*>', s)
        zone = s[b.end():b.end() + 4000] if b else ''
        if re.search(r'<header[^>]*>', zone) or re.search(r'<div[^>]*class="wrap nav"', zone):
            bad_hdr.append(p)
    for h in re.findall(r'(?:href|src)="([^"#:?]+)(?:\?[^"]*)?"', s):
        if h.startswith(('http', 'mailto', 'tel', 'javascript', 'data:', '/')) or h == '':
            continue
        if "'" in h or '+' in h or '${' in h: continue      # JS template fragments
        checked += 1
        if not os.path.exists(h): broken[p].append(h)
print('pages:', pages, '| old-header pages left:', len(bad_hdr))
print('link refs checked:', checked, '| pages with broken refs:', len(broken))
for p, v in list(broken.items())[:12]: print('  ', p, '->', sorted(set(v))[:5])
