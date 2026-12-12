import json, io, os
from PIL import Image

d = json.load(io.open('data/crop-content.json', encoding='utf-8'))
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


tot = shown = noimg = low = notreat = 0
low_by_crop = {}
for ck, cv in d.items():
    if not isinstance(cv, dict):
        continue
    for e in (cv.get('entries') or []):
        tot += 1
        if not treat(e):
            notreat += 1
            continue
        if pick(e):
            shown += 1
            continue
        has = any(clean(e.get(c)) and os.path.exists(clean(e.get(c))) for c in ('img', 'img2', 'img3'))
        if has:
            low += 1
            low_by_crop[cv.get('name_ar') or ck] = low_by_crop.get(cv.get('name_ar') or ck, 0) + 1
        else:
            noimg += 1
print('TOTAL %d | SHOWN %d | NOIMG %d | LOW700 %d | NOTREAT %d' % (tot, shown, noimg, low, notreat))
top = sorted(low_by_crop.items(), key=lambda x: -x[1])[:8]
print('most low-res:', top)
