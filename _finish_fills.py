#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import glob, io, json, os, re

ROOT = '/downloads/hv2'
P = ROOT + '/data/crop-content.json'
cc = json.load(open(P, encoding='utf-8'))

# 1) لاقي كارت الفيوفثثورا في الفلفل بالمسار مش بالـid
for e in cc['pepper']['entries']:
    vals = [(k, e.get(k) or '') for k in ['img'] + ['img%d' % i for i in range(2, 9)]]
    if any('الفيوفثثورا' in v for _, v in vals):
        print('pepper entry:', e['id'], [v for _, v in vals if v])
        if not any((e.get(k) or '') for k in ['img4']):
            e['img4'] = 'images/disease-crops/pepper-الفيوفثثورا-4.jpg'
            print('  set img4 ->', e['img4'])

json.dump(cc, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# 2) مانيفست الجوافة المحدّث: حدّث سطر المصدر على الكارتين
pkg = '/tmp/pg5v2'
f = glob.glob(pkg + '/**/manifest.csv', recursive=True)
if not f:
    print('no pg5v2 manifest'); raise SystemExit
import csv
rows = list(csv.DictReader(io.open(f[0], encoding='utf-8-sig')))


def norm(s):
    import unicodedata
    s = unicodedata.normalize('NFKD', s or '')
    s = re.sub(r'[\u064B-\u0652\u0640]', '', s)
    for a, b in (('أ', 'ا'), ('إ', 'ا'), ('آ', 'ا'), ('ى', 'ي'), ('ة', 'ه')):
        s = s.replace(a, b)
    s = re.sub(r'[^\w\u0600-\u06FF ]', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()


for r in rows:
    name = (r.get('card_name') or r.get('card_name_ar') or '').strip()
    line = (r.get('source_line_ar') or '').strip()
    nn = norm(name)
    ent = next((e for e in cc['guava']['entries'] if norm(e.get('name_ar')) == nn), None)
    if not ent:
        print('  NO CARD', name)
        continue
    hit = 0
    for k in ['img'] + ['img%d' % i for i in range(2, 9)]:
        if ent.get(k):
            ent[k + '_source'] = line
            hit += 1
    print('  source updated on', ent['id'], 'slots:', hit)
json.dump(cc, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
