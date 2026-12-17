# -*- coding: utf-8 -*-
"""تكرارات محتملة بين كروت النشرات والكروت القديمة، بعد شيل اسم المحصول من الاسمين."""
import glob
import json
import os
import re


def nrm(s):
    s = str(s or '')
    s = re.sub(r'[\u064B-\u0652\u0640]', '', s)
    s = s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه')
    s = re.sub(r'[\(\)\-–—،,\.«»]', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()


idx = json.load(open('data/amrad/index.json', encoding='utf-8'))
crop_words = set()
for c in idx['crops']:
    for w in nrm(c['ar']).split():
        crop_words.add(w)
crop_words |= {'محصول', 'محاصيل', 'بنجر', 'السكر', 'فى', 'في', 'على', 'مرض', 'امراض', 'فيروس', 'فطرى', 'بكتيرى'}
FILLER = {'مرض', 'امراض', 'فيروس', 'فطرى', 'بكتيرى', 'فى', 'في', 'على'}

pairs = []
for f in glob.glob('data/amrad/*.json'):
    if f.endswith('index.json'):
        continue
    cards = json.load(open(f, encoding='utf-8'))
    bulls = [c for c in cards if c.get('bulletin')]
    olds = [c for c in cards if not c.get('bulletin')]
    for b in bulls:
        tb = [t for t in nrm(b['name']).split() if t not in crop_words and t not in FILLER]
        for o in olds:
            to = [t for t in nrm(o['name']).split() if t not in crop_words and t not in FILLER]
            if not tb or not to:
                continue
            sb, so = ' '.join(tb), ' '.join(to)
            if sb == so or sb in so or so in sb:
                pairs.append((os.path.basename(f)[:-5], b['name'], o['name']))
print('tight duplicate pairs:', len(pairs))
for p in pairs:
    print('  [%s] نشرة: %s  <>  قديم: %s' % p)
