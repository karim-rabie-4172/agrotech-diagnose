#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""حد ٦ صور للكارت: الزيادة الجديدة تحل محل الأقدم، والملف اللي اتشال يتمسح.

- يملأ الخانات الفاضية (img..img6) بالملفات اللي في /tmp/p40 المانيفست.
- أي كارت عند ٦ ولسه فيه صورة جديدة: تشيل الأقدم (img) وتزحزح الباقي وتضيف الجديدة في img6،
  وتتمسح صورة img القديمة من الديسك لو مش مستخدمة في مكان تاني.
"""
import glob, json, os

ROOT = '/downloads/hv2'
P = ROOT + '/data/crop-content.json'
cc = json.load(open(P, encoding='utf-8'))
SLOTS = ['img'] + ['img%d' % i for i in range(2, 7)]  # 6 خانات

# كل الصور المستخدمة في أي مكان (كروت المحاصيل + كروت الأمراض)
used = set()
for crop, v in cc.items():
    if not isinstance(v, dict):
        continue
    for e in (v.get('entries') or []):
        for k in ['img'] + ['img%d' % i for i in range(2, 9)]:
            p = (e.get(k) or '').split('?')[0]
            if p:
                used.add(os.path.normpath(p))
amrad_used = set()
for f in glob.glob(ROOT + '/data/amrad/*.json'):
    for c in json.load(open(f, encoding='utf-8')):
        if isinstance(c, dict):
            for im in (c.get('images') or []):
                amrad_used.add(os.path.normpath(im.split('?')[0]))

# 1) قص أي كارت فوق ٦ (مع مسح الزيادة)
trimmed = []
for crop, v in cc.items():
    if not isinstance(v, dict):
        continue
    for e in (v.get('entries') or []):
        filled = [k for k in ['img'] + ['img%d' % i for i in range(2, 9)] if e.get(k)]
        if len(filled) <= 6:
            continue
        for k in filled[6:]:
            rel = (e.get(k) or '').split('?')[0]
            e.pop(k, None)
            e.pop(k + '_source', None)
            e.pop(k + '_page', None)
            trimmed.append(rel)
            if rel and os.path.normpath(rel) not in amrad_used:
                fp = ROOT + '/' + rel
                if os.path.exists(fp):
                    os.remove(fp)
                    print('deleted extra', rel)

# 2) املأ المانيفست في الخانات الفاضية لحد ٦
f = glob.glob('/tmp/p40/**/mapping*.json', recursive=True)
items = json.load(open(f[0], encoding='utf-8'))
items = items['items'] if isinstance(items, dict) else items
placed = 0
unplaced = []
for it in items:
    ck = it.get('crop')
    rel = it.get('file')
    if not os.path.exists(ROOT + '/' + rel):
        continue
    ent = None
    for e in cc[ck]['entries']:
        vals = [(e.get(k) or '').split('?')[0] for k in ['img'] + ['img%d' % i for i in range(2, 9)]]
        if rel in vals:
            ent = e
            break
    if ent is not None:
        continue
    ent = next((e for e in cc[ck]['entries'] if (e.get('id') or '') == (it.get('id') or '')), None)
    if ent is None:
        unplaced.append((ck, it.get('id'), rel, 'no card'))
        continue
    free = next((k for k in SLOTS if not ent.get(k)), None)
    if free:
        ent[free] = rel
        ent[free + '_source'] = (it.get('source_line_ar') or '').strip()
        placed += 1
        continue
    # الكارت مليان ٦: الأقدم يمشي
    oldest = SLOTS[0]
    old_rel = (ent.get(oldest) or '').split('?')[0]
    for i in range(len(SLOTS) - 1):
        a, b = SLOTS[i], SLOTS[i + 1]
        ent[a] = ent.get(b)
        ent[a + '_source'] = ent.get(b + '_source')
    ent[SLOTS[-1]] = rel
    ent[SLOTS[-1] + '_source'] = (it.get('source_line_ar') or '').strip()
    placed += 1
    print('replaced oldest', old_rel, '->', rel)
    if old_rel and os.path.normpath(old_rel) not in amrad_used:
        fp = ROOT + '/' + old_rel
        still = any(old_rel == ((x.get(k) or '').split('?')[0])
                    for v in cc.values() if isinstance(v, dict)
                    for x in (v.get('entries') or [])
                    for k in ['img'] + ['img%d' % i for i in range(2, 9)])
        if os.path.exists(fp) and not still:
            os.remove(fp)
            print('  deleted displaced', old_rel)

json.dump(cc, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('placed', placed, 'unplaced', len(unplaced))
for u in unplaced:
    print('  UNPLACED', u)
