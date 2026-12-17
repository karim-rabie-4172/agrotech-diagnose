#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import csv, io, json, os
from PIL import Image

ROOT = '/downloads/hv2'
SRC = '/tmp/h4'
KEY = {'القطن': 'cotton', 'الملوخية': 'molokhia', 'الموز': 'banana', 'المانجو': 'mango',
       'الكمثرى': 'pear', 'الكاكا': 'persimmon', 'الكتان': 'flax', 'الحمص': 'chickpea',
       'اللوبيا': 'cowpea', 'العدس': 'lentil', 'الجوافة': 'guava', 'الفراولة': 'strawberry',
       'المشمش': 'apricot', 'السلق': 'chard'}
rows = list(csv.DictReader(io.open('/downloads/manifest-c4caec1c.csv', encoding='utf-8-sig')))
cred = json.load(open(ROOT + '/data/hero-credits.json', encoding='utf-8'))
done = []
for r in rows:
    crop = r['crop_ar'].strip()
    k = KEY.get(crop)
    if not k:
        print('NO KEY', crop)
        continue
    src = os.path.join(SRC, r['file'].strip())
    with Image.open(src) as im:
        im = im.convert('RGB')
        print('  %-11s %s' % (k, im.size))
        im.save(os.path.join(ROOT, 'images/heroes/%s.jpg' % k), 'JPEG', quality=86, optimize=True)
    line = r['source_line_ar'].strip()
    if len(line) > 400:
        line = 'صورة من ويكيميديا كومنز — ملف: %s — رخصة: %s — %s' % (
            r['commons_file'].strip(), r['license'].strip(), r['source_page'].strip())
        print('  CLEANED credit:', line[:160])
    cred[k] = [line, r['source_page'].strip()]
    done.append(k)
json.dump(cred, open(ROOT + '/data/hero-credits.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('installed', len(done), done)
