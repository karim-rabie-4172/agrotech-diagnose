# -*- coding: utf-8 -*-
"""يقارن مجموع أعداد الكروت في بلوك «اختار القسم» مع index.json ويطلّع الفروق."""
import json
import re


def nrm(s):
    s = str(s or '')
    s = re.sub(r'[\u064B-\u0652\u0640]', '', s)
    s = s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه')
    return re.sub(r'\s+', ' ', s).strip()


idx = json.load(open('data/amrad/index.json', encoding='utf-8'))
nav = json.load(open('data/amrad-nav.json', encoding='utf-8'))
m = {nrm(c['ar']): c['n'] for c in idx['crops']}
tot = 0
for g in nav['groups']:
    s = 0
    rows = []
    for c in g['crops']:
        n = m.get(nrm(c['ar']), c.get('n') or 0)
        s += n
        rows.append((c['ar'], c.get('n'), n))
    print(g['title'], s)
    tot += s
print('sum', tot, '| index total', sum(c['n'] for c in idx['crops']))
print('--- crops where nav n differs from index n:')
for g in nav['groups']:
    for c in g['crops']:
        k = nrm(c['ar'])
        if k in m and m[k] != (c.get('n') or 0):
            print('  ', g['title'], c['ar'], c.get('n'), '->', m[k])
print('--- index crops not present in nav:')
navset = set(nrm(c['ar']) for g in nav['groups'] for c in g['crops'])
for c in idx['crops']:
    if nrm(c['ar']) not in navset:
        print('  ', c['ar'], c['n'])
