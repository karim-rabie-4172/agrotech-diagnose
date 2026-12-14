# -*- coding: utf-8 -*-
"""Adds the shell-fix.css link to every page that carries the new shell header.
Dry-run by default; --apply writes."""
import re, glob, os, sys, json, collections

APPLY = '--apply' in sys.argv
SKIP_PREFIX = ('preview-', '_')
LINK = '<link rel="stylesheet" href="shell-fix.css">'

stats = collections.Counter()
touched = []
for p in sorted(glob.glob('*.html')):
    if os.path.basename(p).startswith(SKIP_PREFIX):
        stats['skipped: preview/fragment'] += 1
        continue
    s = open(p, encoding='utf-8', errors='ignore').read()
    if '<header class="hd"' not in s:
        stats['skipped: no new header'] += 1
        continue
    if 'shell-fix.css' in s:
        stats['already linked'] += 1
        continue
    m = re.search(r'<link rel="stylesheet" href="shop\.css[^"]*">', s)
    if m:
        s2 = s[:m.end()] + '\n' + LINK + s[m.end():]
        how = 'after shop.css'
    else:
        h = re.search(r'</head>', s, re.I)
        if not h:
            stats['skipped: no </head>'] += 1
            continue
        s2 = s[:h.start()] + LINK + '\n' + s[h.start():]
        how = 'before </head>'
    stats['linked (%s)' % how] += 1
    touched.append(p)
    if APPLY:
        open(p, 'w', encoding='utf-8').write(s2)

print(('APPLIED' if APPLY else 'DRY-RUN'), json.dumps(dict(stats), ensure_ascii=False, indent=1))
print('files:', len(touched))
