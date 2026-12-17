#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""دفعة ٤١: صور لكروت الأمراض اللي كانت فاضية (amrad) — ربط بالاسم العربي من المانيفست."""
import csv, glob, io, json, os, re, unicodedata
from PIL import Image

ROOT = '/downloads/hv2'
PKG = '/tmp/p41'
TSV = '/downloads/no-photo-82-ids-38f84a81.tsv'


def norm(s):
    s = unicodedata.normalize('NFKD', s or '')
    s = re.sub(r'[\u064B-\u0652\u0640]', '', s)
    for a, b in (('أ', 'ا'), ('إ', 'ا'), ('آ', 'ا'), ('ى', 'ي'), ('ة', 'ه')):
        s = s.replace(a, b)
    s = re.sub(r'[^\w\u0600-\u06FF ]', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()


ids = {}
for r in csv.DictReader(io.open(TSV, encoding='utf-8-sig'), delimiter='\t'):
    ids.setdefault((r['crop_key'], norm(r['name_ar'])), r['card_id'])

f = glob.glob(PKG + '/**/mapping*.json', recursive=True)[0]
items = json.load(io.open(f, encoding='utf-8'))
items = items['items'] if isinstance(items, dict) else items

seen = set()
ok = 0
for it in items:
    ck = it['crop']
    key = (ck, it['name_ar'], it['file'])
    if key in seen:
        continue
    seen.add(key)
    cards_path = ROOT + '/data/amrad/%s.json' % ck
    if not os.path.exists(cards_path):
        print('NO AMRAD FILE', ck)
        continue
    cards = json.load(open(cards_path, encoding='utf-8'))
    n = norm(it['name_ar'])
    cands = [c for c in cards if norm(c['name']) == n]
    if not cands:
        cands = [c for c in cards if n and (n[:10] in norm(c['name']) or norm(c['name'])[:10] in n)]
    if len(cands) != 1:
        print('AMBIGUOUS', ck, it['name_ar'], '->', [c['name'] for c in cands][:4], '| card_id', ids.get((ck, n)))
        continue
    c = cands[0]
    if c.get('images'):
        print('ALREADY HAS IMAGE', ck, c['name'], c['images'])
        continue
    src = PKG + '/' + it['file']
    stem = os.path.splitext(os.path.basename(src))[0]
    dst = 'images/amrad/%s.webp' % stem
    with Image.open(src) as im:
        print('  %-9s %-28s %s' % (ck, c['name'][:26], im.size))
        im.convert('RGB').save(ROOT + '/' + dst, 'WEBP', quality=84, method=6)
    c['images'] = [dst]
    c['img_srcs'] = [it['source_line_ar'].strip()]
    c['img_licenses'] = [it.get('license', '')]
    c['img_src'] = c['img_srcs'][0]
    json.dump(cards, open(cards_path, 'w', encoding='utf-8'), ensure_ascii=False)
    ok += 1
    print('OK', ck, c['name'], '->', dst)
print('installed', ok, 'unique files:', len(seen))
