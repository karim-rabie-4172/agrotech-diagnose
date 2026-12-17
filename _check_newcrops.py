# -*- coding: utf-8 -*-
"""فحص المحاصيل الجديدة بعد دفعة الشعير/الذرة الرفيعة: هل ليها مفاتيح وزراير وملفات؟"""
import glob
import json
import os
import zipfile

idx = json.load(open('data/amrad/index.json', encoding='utf-8'))
pages = set(os.path.basename(f)[len('amrad-crop-'):-len('.html')] for f in glob.glob('amrad-crop-*.html'))
h = open('amrad.html', encoding='utf-8').read()
print('crops', len(idx['crops']))
print('crops without page:')
for c in idx['crops']:
    if c['key'] not in pages:
        print('  ', c['key'], '|', c['ar'], '| n =', c['n'],
              '| file:', os.path.exists('data/amrad/%s.json' % c['key']),
              '| button:', ('data-key="%s"' % c['key']) in h)
z = zipfile.ZipFile('/downloads/barley_sorghum_cards-d6451578.zip')
name = [x for x in z.namelist() if x.endswith('.json')][0]
print('--- batch cards:')
for c in json.loads(z.read(name)):
    print('  crop:', c.get('crop'), '| name:', c.get('name_ar'))
