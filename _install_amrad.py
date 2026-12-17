#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""تركيب صورة على كارت amrad: card_id = <cropkey>-<index 1-based> أو <cropkey>-<name_ar>."""
import csv, glob, io, json, os, re, sys
from PIL import Image

ROOT = '/downloads/hv2'
PKG = sys.argv[1]
MAXIMG = 6

# 1) مصدر البنود: mapping*.json أو manifest.csv
mf = glob.glob(PKG + '/**/mapping*.json', recursive=True) + glob.glob(PKG + '/**/manifest.json', recursive=True)
if mf:
    d = json.load(io.open(mf[0], encoding='utf-8'))
    items = d['items'] if isinstance(d, dict) else d
else:
    csvp = glob.glob(PKG + '/**/manifest.csv', recursive=True)[0]
    rows = list(csv.DictReader(io.open(csvp, encoding='utf-8-sig')))
    items = [{
        'crop': (r.get('crop') or '').strip(),
        'card_name_ar': (r.get('card_name') or r.get('card_name_ar') or '').strip(),
        'card_id': (r.get('card_id') or '').strip(),
        'slot': (r.get('slot') or '').strip(),
        'file': (r.get('image_file') or r.get('file') or '').strip(),
        'source_line_ar': (r.get('source_line_ar') or '').strip(),
    } for r in rows]

CROPKEY = {'المانجو': 'mango', 'الموالح': 'citrus', 'العنب': 'grape', 'الطماطم': 'tomato',
           'البطاطس': 'potato', 'القمح': 'wheat', 'الأرز': 'rice', 'الذرة': 'maize'}

def load_amrad(ck):
    p = ROOT + '/data/amrad/%s.json' % ck
    if not os.path.exists(p):
        return None, p
    return json.load(io.open(p, encoding='utf-8')), p

placed = 0
for it in items:
    cid = it.get('card_id') or ''
    if not cid:
        ck = CROPKEY.get(it.get('crop') or '', (it.get('crop') or '').strip())
        cid = '%s-%s' % (ck, it.get('card_name_ar'))
    src = PKG + '/' + it['file']
    if not os.path.exists(src):
        alt = glob.glob(PKG + '/**/' + os.path.basename(it['file']), recursive=True)
        if alt:
            src = alt[0]
    if not os.path.exists(src):
        print('MISSING', src); continue
    dst = 'images/amrad/%s.webp' % os.path.splitext(os.path.basename(src))[0]
    with Image.open(src) as im:
        print('  %-50s %s' % (os.path.basename(src)[:48], im.size))
        im.convert('RGB').save(ROOT + '/' + dst, 'WEBP', quality=84, method=6)
    ck = cid.split('-')[0]
    cards, path = load_amrad(ck)
    if cards is None:
        print('NO CROP FILE', ck); continue
    card = None
    m = re.match(r'^%s-(\d+)$' % re.escape(ck), cid)
    if m:
        i = int(m.group(1)) - 1
        if 0 <= i < len(cards):
            card = cards[i]
    if card is None:
        name = cid[len(ck) + 1:]
        card = next((c for c in cards if (c.get('name') or '') == name), None)
    if card is None:
        print('NO CARD', cid); continue
    imgs = card.setdefault('images', [])
    if dst in [x.split('?')[0] for x in imgs]:
        print('ALREADY', cid); continue
    if len(imgs) >= MAXIMG:
        old = imgs.pop(0)
        for arr in ('img_srcs', 'img_licenses'):
            if card.get(arr):
                card[arr].pop(0)
        print('  cap %d: removed oldest %s' % (MAXIMG, old))
    imgs.append(dst)
    card.setdefault('img_srcs', []).append(it.get('source_line_ar', '').strip())
    card.setdefault('img_licenses', []).append('')
    placed += 1
    print('OK', ck, card.get('name'), 'images=%d' % len(imgs))
    json.dump(cards, io.open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('placed', placed, 'of', len(items))
