#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import csv, io, json, os, re, unicodedata
from PIL import Image

ROOT = '/downloads/hv2'
PKG = '/tmp/plf/agrotech-leafy-final'
CMAP = {'الخبازي': 'mallow', 'الترمس': 'lupin'}


def norm(s):
    s = unicodedata.normalize('NFKD', s or '')
    s = re.sub(r'[\u064B-\u0652\u0640]', '', s)
    for a, b in (('أ', 'ا'), ('إ', 'ا'), ('آ', 'ا'), ('ى', 'ي'), ('ة', 'ه')):
        s = s.replace(a, b)
    s = re.sub(r'[^\w\u0600-\u06FF ]', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()


for r in csv.DictReader(io.open(PKG + '/manifest.csv', encoding='utf-8-sig')):
    crop = r['crop'].strip()
    ck = CMAP.get(crop)
    if not ck:
        print('NO CROP MAP', crop)
        continue
    p = ROOT + '/data/amrad/%s.json' % ck
    if not os.path.exists(p):
        print('NO FILE', p)
        continue
    cards = json.load(open(p, encoding='utf-8'))
    n = norm(r['card_name_ar'])
    pick = [c for c in cards if norm(c['name']) == n] or \
           [c for c in cards if n[:10] in norm(c['name']) or norm(c['name'])[:10] in n]
    if len(pick) != 1:
        print('SKIP', crop, r['card_name_ar'], '->', [c['name'] for c in pick][:3])
        continue
    c = pick[0]
    src = PKG + '/' + r['file'].strip()
    dst = 'images/amrad/%s-%s.webp' % (ck, os.path.splitext(os.path.basename(src))[0].replace('_', '-'))
    with Image.open(src) as im:
        print('  %-28s %s' % (c['name'][:26], im.size))
        im.convert('RGB').save(ROOT + '/' + dst, 'WEBP', quality=84, method=6)
    c.setdefault('images', []).append(dst)
    c.setdefault('img_srcs', []).append(r['source_line_ar'].strip())
    c.setdefault('img_licenses', []).append((r.get('license') or '').strip())
    c['img_src'] = c['img_srcs'][0]
    json.dump(cards, open(p, 'w', encoding='utf-8'), ensure_ascii=False)
    print('OK', ck, c['name'], '->', dst, len(c['images']), 'imgs')
