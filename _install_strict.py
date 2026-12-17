#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""مركّب صارم: يستنتج مفتاح المحصول من أول الـcard_id (أطول مفتاح مطابق) وبعده يطابق الـid بالظبط."""
import glob, json, os, re, sys
from PIL import Image


from PIL import Image, ImageChops

def _same_image(a, b):
    try:
        ia = Image.open(a).convert('RGB')
        ib = Image.open(b).convert('RGB')
    except Exception:
        return False
    if ia.size != ib.size:
        return False
    return ImageChops.difference(ia, ib).getbbox() is None

def _unique_dst(root, dst):
    base, ext = os.path.splitext(dst)
    for suf in ['-b', '-c', '-d', '-e', '-f', '-g', '-h']:
        cand = base + suf + ext
        if not os.path.exists(root + '/' + cand):
            return cand
    n = 2
    while True:
        cand = '%s-%d%s' % (base, n, ext)
        if not os.path.exists(root + '/' + cand):
            return cand
        n += 1

ROOT = '/downloads/hv2'
PKG = sys.argv[1]
SLOTS = ['img'] + ['img%d' % i for i in range(2, 7)]
cc = json.load(open(ROOT + '/data/crop-content.json', encoding='utf-8'))
KEYS = sorted([k for k, v in cc.items() if isinstance(v, dict)], key=len, reverse=True)
f = glob.glob(PKG + '/**/mapping*.json', recursive=True) + glob.glob(PKG + '/**/manifest.json', recursive=True)
items = json.load(open(f[0], encoding='utf-8'))
items = items['items'] if isinstance(items, dict) else items


def resolve(cid):
    for k in KEYS:
        if cid == k:
            continue
        if cid.startswith(k + '-'):
            rest = cid[len(k) + 1:]
            entries = cc[k].get('entries') or []
            e = next((x for x in entries if (x.get('id') or '') == rest), None)
            if e:
                return k, e
            e = next((x for x in entries if re.sub(r'-\d+$', '', rest) == (x.get('id') or '')), None)
            if e:
                return k, e
    return None, None


placed = 0
for it in items:
    cid = it['card_id']
    src = PKG + '/' + it['file']
    if not os.path.exists(src):
        alt = glob.glob(PKG + '/**/' + os.path.basename(it['file']), recursive=True)
        if alt:
            src = alt[0]
    if not os.path.exists(src):
        print('MISSING', src); continue
    dst = 'images/amrad/%s.webp' % os.path.splitext(os.path.basename(src))[0]
    if os.path.exists(ROOT + '/' + dst) and not _same_image(ROOT + '/' + dst, src):
        nd = _unique_dst(ROOT, dst)
        print('RENAME %s -> %s (الاسم كان مستخدم لصورة تانية)' % (os.path.basename(dst), os.path.basename(nd)))
        dst = nd
    k, ent = resolve(cid)
    if not ent:
        print('NO CARD', cid); continue
    with Image.open(src) as im:
        im.convert('RGB').save(ROOT + '/' + dst, 'WEBP', quality=84, method=6)
    if any((ent.get(s) or '').split('?')[0] == dst for s in SLOTS):
        continue
    free = next((s for s in SLOTS if not ent.get(s)), None)
    if free:
        ent[free] = dst
        ent[free + '_source'] = it['source_line_ar'].strip()
        placed += 1
        print('OK', k, ent['id'], free)
        continue
    old = (ent.get(SLOTS[0]) or '').split('?')[0]
    for i in range(len(SLOTS) - 1):
        a, b = SLOTS[i], SLOTS[i + 1]
        ent[a] = ent.get(b)
        ent[a + '_source'] = ent.get(b + '_source')
    ent[SLOTS[-1]] = dst
    ent[SLOTS[-1] + '_source'] = it['source_line_ar'].strip()
    placed += 1
    print('REPLACED', k, ent['id'], old, '->', dst)
json.dump(cc, open(ROOT + '/data/crop-content.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('placed', placed, 'of', len(items))
