# -*- coding: utf-8 -*-
"""تنظيف دفعة الذرة الرفيعة:
- كارت الأصداء يروح لمحصول القمح (ومحصول «محاصيل الحبوب» يتشال تاني).
- كارت التفحمات الجديد يتدمج مع كارت التفحمات القديم في الذرة الرفيعة.
"""
import io
import json
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
IDX = os.path.join(ROOT, 'data', 'amrad', 'index.json')
idx = json.load(io.open(IDX, encoding='utf-8'))


def load(key):
    return json.load(io.open(os.path.join(ROOT, 'data', 'amrad', key + '.json'), encoding='utf-8'))


def save(key, cards):
    json.dump(cards, io.open(os.path.join(ROOT, 'data', 'amrad', key + '.json'), 'w', encoding='utf-8'),
              ensure_ascii=False)


def reindex(key, cards):
    counts = {}
    for c in cards:
        counts[c['sec']] = counts.get(c['sec'], 0) + 1
    for c in idx['crops']:
        if c['key'] == key:
            c['n'] = len(cards)
            c['counts'] = counts


# 1) كارت الأصداء → القمح
grain = [c for c in idx['crops'] if c['ar'] == 'محاصيل الحبوب']
if grain:
    gkey = grain[0]['key']
    gcards = load(gkey)
    wheat = load('wheat')
    names = {c['name']: i for i, c in enumerate(wheat)}
    for c in gcards:
        c['crop'] = 'القمح'
        if c['name'] in names:
            wheat[names[c['name']]] = c
        else:
            wheat.append(c)
    save('wheat', wheat)
    reindex('wheat', wheat)
    os.remove(os.path.join(ROOT, 'data', 'amrad', gkey + '.json'))
    idx['crops'] = [c for c in idx['crops'] if c['key'] != gkey]
    hp = os.path.join(ROOT, 'amrad.html')
    h = io.open(hp, encoding='utf-8').read()
    import re
    m = re.search(r'<button class="am-crop"[^>]*data-key="%s"[^>]*>.*?</button>' % gkey, h, re.S)
    if m:
        h = h.replace(m.group(0), '', 1)
        io.open(hp, 'w', encoding='utf-8').write(h)
    print('grain crop removed again | wheat now', len(wheat))

# 2) دمج كارتَي التفحمات في الذرة الرفيعة
sor = load('sorghum')
smuts = [c for c in sor if 'التفحم' in c['name']]
if len(smuts) > 1:
    keep = [c for c in smuts if 'الدخن' in c['name']][0]
    drop = [c for c in smuts if c is not keep]
    for d in drop:
        for f in ('symptoms', 'control'):
            a, b = str(keep.get(f) or ''), str(d.get(f) or '')
            if len(b) > len(a):
                keep[f] = b
        acts, seen = [], set()
        for src in (keep.get('actives') or [], d.get('actives') or []):
            for a in src:
                k = a.get('actives')
                if k not in seen:
                    seen.add(k)
                    acts.append(a)
        keep['actives'] = acts
        imgs = list(keep.get('images') or [])
        srcs = list(keep.get('img_srcs') or [])
        lics = list(keep.get('img_licenses') or [])
        for i, im in enumerate(d.get('images') or []):
            if im not in imgs:
                imgs.append(im)
                srcs.append((d.get('img_srcs') or [''])[i] if i < len(d.get('img_srcs') or []) else '')
                lics.append((d.get('img_licenses') or [''])[i] if i < len(d.get('img_licenses') or []) else '')
        keep['images'], keep['img_srcs'], keep['img_licenses'] = imgs, srcs, lics
        keep['merged_from'] = d['name']
        sor.remove(d)
    save('sorghum', sor)
    reindex('sorghum', sor)
    print('sorghum smut cards merged | now', len(sor))

json.dump(idx, io.open(IDX, 'w', encoding='utf-8'), ensure_ascii=False)
print('crops', len(idx['crops']), '| total', sum(c['n'] for c in idx['crops']))
