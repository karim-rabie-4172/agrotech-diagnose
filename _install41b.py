#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""dill + radish: الكارت عنده صورة بالفعل، نضيف صورة كورنيل كصورة تانية."""
import glob, json, os, re, unicodedata
from PIL import Image

ROOT = '/downloads/hv2'
PKG = '/tmp/p41'
items = json.load(open(glob.glob(PKG + '/**/mapping*.json', recursive=True)[0], encoding='utf-8'))
items = items['items'] if isinstance(items, dict) else items


def norm(s):
    s = unicodedata.normalize('NFKD', s or '')
    s = re.sub(r'[\u064B-\u0652\u0640]', '', s)
    for a, b in (('أ', 'ا'), ('إ', 'ا'), ('آ', 'ا'), ('ى', 'ي'), ('ة', 'ه')):
        s = s.replace(a, b)
    s = re.sub(r'[^\w\u0600-\u06FF ]', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()


TARGET = {('dill', 'تبقع الأوراق (سيركوسبوريوم)'), ('radish', 'التقرح الجذري (كلاب روت)')}
seen = set()
for it in items:
    k = (it['crop'], it['name_ar'])
    if k not in TARGET or k in seen:
        continue
    seen.add(k)
    p = ROOT + '/data/amrad/%s.json' % it['crop']
    cards = json.load(open(p, encoding='utf-8'))
    n = norm(it['name_ar'])
    c = next((x for x in cards if norm(x['name']) == n), None)
    if not c:
        print('NO CARD', k)
        continue
    src = PKG + '/' + it['file']
    dst = 'images/amrad/%s.webp' % os.path.splitext(os.path.basename(src))[0]
    with Image.open(src) as im:
        print('  %-8s %-30s %s' % (it['crop'], c['name'][:28], im.size))
        im.convert('RGB').save(ROOT + '/' + dst, 'WEBP', quality=84, method=6)
    c.setdefault('images', []).append(dst)
    c.setdefault('img_srcs', []).append(it['source_line_ar'].strip())
    c.setdefault('img_licenses', []).append(it.get('license', ''))
    json.dump(cards, open(p, 'w', encoding='utf-8'), ensure_ascii=False)
    print('OK', it['crop'], c['name'], '->', dst, len(c['images']), 'imgs')
