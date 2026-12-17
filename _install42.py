#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""دفعة ٤٢: التركيب بالـcard_id الرسمي (crop_key-index) مع التحقق من الاسم."""
import glob, json, os, re, unicodedata
from PIL import Image

ROOT = '/downloads/hv2'
PKG = '/tmp/p42'


def norm(s):
    s = unicodedata.normalize('NFKD', s or '')
    s = re.sub(r'[\u064B-\u0652\u0640]', '', s)
    for a, b in (('أ', 'ا'), ('إ', 'ا'), ('آ', 'ا'), ('ى', 'ي'), ('ة', 'ه')):
        s = s.replace(a, b)
    s = re.sub(r'[^\w\u0600-\u06FF ]', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()


items = json.load(open(glob.glob(PKG + '/**/mapping*.json', recursive=True)[0], encoding='utf-8'))
items = items['items'] if isinstance(items, dict) else items

cache = {}
ok = 0
for it in items:
    cid = it['card_id']
    ck, idx = cid.rsplit('-', 1)
    idx = int(idx) - 1
    if ck not in cache:
        p = ROOT + '/data/amrad/%s.json' % ck
        cache[ck] = (p, json.load(open(p, encoding='utf-8')))
    p, cards = cache[ck]
    if idx >= len(cards):
        print('OUT OF RANGE', cid)
        continue
    c = cards[idx]
    if norm(c['name'])[:10] != norm(it['name_ar'])[:10]:
        print('NAME MISMATCH', cid, '| card:', c['name'], '| manifest:', it['name_ar'])
        continue
    src = PKG + '/' + it['file']
    if not os.path.exists(src):
        print('MISSING FILE', src)
        continue
    dst = 'images/amrad/%s.webp' % os.path.splitext(os.path.basename(src))[0]
    with Image.open(src) as im:
        print('  %-14s %-30s %s' % (cid, c['name'][:28], im.size))
        im.convert('RGB').save(ROOT + '/' + dst, 'WEBP', quality=84, method=6)
    c.setdefault('images', []).append(dst)
    c.setdefault('img_srcs', []).append(it['source_line_ar'].strip())
    c.setdefault('img_licenses', []).append(it.get('license', ''))
    c['img_src'] = c['img_srcs'][0]
    ok += 1
    print('OK', cid, c['name'], '->', dst, len(c['images']), 'imgs')

for ck, (p, cards) in cache.items():
    json.dump(cards, open(p, 'w', encoding='utf-8'), ensure_ascii=False)
print('installed', ok, 'of', len(items))
