#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json, csv, os, io
from PIL import Image

ROOT = '/downloads/hv2'
KEY = {'بنجر السكر': 'sugarbeet', 'التين الشوكي': 'pricklypear', 'الترمس': 'lupin',
       'الذرة الرفيعة': 'sorghum', 'الكسبرة': 'coriander', 'الشبت': 'dill',
       'الكرات': 'leek', 'نخيل السايكس': 'cycadpalm', 'النخيل': 'datepalm'}
rows = list(csv.DictReader(io.open('/downloads/manifest-601c0f2f.csv', encoding='utf-8-sig')))
cred = json.load(open(ROOT + '/data/hero-credits.json', encoding='utf-8'))
done = []
for r in rows:
    crop = r['crop_ar'].strip()
    k = KEY[crop]
    src = os.path.join('/tmp/h3', r['file'].strip())
    with Image.open(src) as im:
        im = im.convert('RGB')
        print('  %-12s %s' % (k, im.size))
        im.save(os.path.join(ROOT, 'images/heroes/%s.jpg' % k), 'JPEG', quality=86, optimize=True)
    line = r['source_line_ar'].strip()
    if len(line) > 400:
        line = ('صورة من ويكيميديا كومنز — ملف: %s — المصور: Kolforn — رخصة: CC BY-SA 4.0 — %s'
                % (r['commons_file'].strip(), r['source_page'].strip()))
        print('  CLEANED credit:', line)
    cred[k] = [line, r['source_page'].strip()]
    done.append(k)
json.dump(cred, open(ROOT + '/data/hero-credits.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('installed', len(done), done)
