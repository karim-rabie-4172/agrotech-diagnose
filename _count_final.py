import io, json, os
from PIL import Image

d = json.load(io.open('data/crop-content.json', encoding='utf-8'))
HX = json.load(io.open('data/hidden-crosscrop.json', encoding='utf-8'))
cache = {}


def clean(x):
    return (x or '').split('?')[0]


def w(p):
    p = clean(p)
    if not p:
        return 0
    if p in cache:
        return cache[p]
    try:
        with Image.open(p) as im:
            cache[p] = im.size[0]
    except Exception:
        cache[p] = 0
    return cache[p]


def pick(e):
    for c in (e.get('img'), e.get('img2'), e.get('img3')):
        if clean(c) and os.path.exists(clean(c)) and w(c) >= 700:
            return clean(c)
    for g in (e.get('imgs') or []):
        p = clean(g.get('src') if isinstance(g, dict) else g)
        if p and os.path.exists(p) and w(p) >= 700:
            return p
    return ''


def treat(e):
    cc = e.get('control') or {}
    return any((cc.get(k) or '').strip() for k in ('cultural', 'biological', 'chemical')) or bool(e.get('control_extra'))


tot = shown = noimg = low = notreat = xc = 0
for ck, cv in d.items():
    if not isinstance(cv, dict):
        continue
    for e in (cv.get('entries') or []):
        tot += 1
        if not treat(e):
            notreat += 1
            continue
        if not pick(e):
            has = any(clean(e.get(c)) and os.path.exists(clean(e.get(c))) for c in ('img', 'img2', 'img3'))
            if has:
                low += 1
            else:
                noimg += 1
            continue
        if ('%s|%s' % (ck, (e.get('id') or '').strip())) in HX:
            xc += 1
            continue
        shown += 1
print('TOTAL %d | SHOWN %d | NOIMG %d | LOW700 %d | CROSS-CROP %d | NOTREAT %d'
      % (tot, shown, noimg, low, xc, notreat))
