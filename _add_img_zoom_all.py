# -*- coding: utf-8 -*-
"""يضمن إن js/img-zoom.js محمّل في كل صفحة فيها صور (lightbox لكل صورة)."""
import io, glob, os, re
TAG = '<script src="js/img-zoom.js" defer></script>'
SKIP_FILES = {'_one120.html', '_one94.html', '_rows.html', '_seed.html', 'google1e712047ab8655bc.html'}
n = 0
for p in sorted(glob.glob('*.html')):
    if p in SKIP_FILES:
        continue
    h = io.open(p, encoding='utf-8').read()
    if 'img-zoom.js' in h:
        continue
    if '<img' not in h:
        continue
    if '</body>' in h:
        h = h.replace('</body>', TAG + '</body>', 1)
    else:
        h = h + TAG
    io.open(p, 'w', encoding='utf-8').write(h)
    n += 1
print('pages got img-zoom.js', n)
