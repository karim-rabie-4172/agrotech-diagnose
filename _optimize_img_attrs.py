# -*- coding: utf-8 -*-
"""يضيف loading=lazy و decoding=async و width/height لكل صورة في صفحات الموقع."""
import io, re, os, glob
from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
dims = {}
def get_dims(src):
    if src in dims:
        return dims[src]
    p = os.path.join(ROOT, src.split('?')[0])
    d = None
    if os.path.exists(p):
        try:
            with Image.open(p) as im:
                d = im.size
        except Exception:
            d = None
    dims[src] = d
    return d

IMG = re.compile(r'<img\b[^>]*>')
SKIP = {'_one120.html', '_one94.html', '_rows.html', '_seed.html', '_perf_amrad.html', 'google1e712047ab8655bc.html'}

files = sorted(glob.glob('*.html'))
tot = {'lazy': 0, 'dim': 0, 'files': 0}
for p in files:
    if p in SKIP:
        continue
    h = io.open(p, encoding='utf-8').read()
    if '<img' not in h:
        continue
    n = {'lazy': 0, 'dim': 0}

    def rep(m):
        tag = m.group(0)
        src = re.search(r'src="([^"]+)"', tag)
        new = tag
        if 'loading=' not in new:
            new = new[:-1] + ' loading="lazy" decoding="async">'
            n['lazy'] += 1
        elif 'decoding=' not in new:
            new = new[:-1] + ' decoding="async">'
        if src and 'width=' not in new:
            d = get_dims(src.group(1))
            if d:
                new = new[:-1] + ' width="%d" height="%d">' % (d[0], d[1])
                n['dim'] += 1
        return new

    h2 = IMG.sub(rep, h)
    if h2 != h:
        io.open(p, 'w', encoding='utf-8').write(h2)
        tot['lazy'] += n['lazy']; tot['dim'] += n['dim']; tot['files'] += 1
print('files changed', tot['files'], '| lazy added', tot['lazy'], '| dims added', tot['dim'])
