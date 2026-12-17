#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import csv, io, json, os, re, unicodedata
from PIL import Image

ROOT = '/downloads/hv2'
PKG = '/tmp/pg4/agrotech-guava-batch4'
CMAP = {'الجوافة': 'guava'}


def norm(s):
    s = unicodedata.normalize('NFKD', s or '')
    s = re.sub(r'[\u064B-\u0652\u0640]', '', s)
    for a, b in (('أ', 'ا'), ('إ', 'ا'), ('آ', 'ا'), ('ى', 'ي'), ('ة', 'ه')):
        s = s.replace(a, b)
    s = re.sub(r'[^\w\u0600-\u06FF ]', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()


for r in csv.DictReader(io.open(PKG + '/manifest.csv', encoding='utf-8-sig')):
    ck = CMAP[r['crop'].strip()]
    p = ROOT + '/data/amrad/%s.json' % ck
    cards = json.load(open(p, encoding='utf-8'))
    n = norm(r['card_name'])
    pick = [c for c in cards if norm(c['name']) == n] or \
           [c for c in cards if n[:12] in norm(c['name']) or norm(c['name'])[:12] in n]
    if len(pick) != 1:
        print('SKIP', r['card_name'], '->', [c['name'] for c in pick][:3])
        continue
    c = pick[0]
    src = PKG + '/' + r['image_file'].strip()
    dst = 'images/amrad/guava-%s.webp' % os.path.splitext(os.path.basename(src))[0]
    with Image.open(src) as im:
        print('  %-30s %s' % (c['name'][:28], im.size))
        im.convert('RGB').save(ROOT + '/' + dst, 'WEBP', quality=84, method=6)
    c.setdefault('images', []).append(dst)
    c.setdefault('img_srcs', []).append(r['source_line_ar'].strip())
    c.setdefault('img_licenses', []).append('CC BY 4.0')
    c['img_src'] = c['img_srcs'][0]
    json.dump(cards, open(p, 'w', encoding='utf-8'), ensure_ascii=False)
    print('OK', c['name'], '->', dst, len(c['images']), 'imgs')
