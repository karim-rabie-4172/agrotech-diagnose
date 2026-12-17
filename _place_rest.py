#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يحط أي صورة من الحزمة لسه مش على كارت؛ لو الكارت مليان ٦: الجديدة تحل محل الأقدم
والملف اللي اتشال يتمسح بشرط إنه مش مستخدم في مكان تاني (كروت أمراض / مكتبة / صفحات)."""
import glob, json, os, sys

ROOT = '/downloads/hv2'
PKG = sys.argv[1]
SLOTS = ['img'] + ['img%d' % i for i in range(2, 7)]
cc = json.load(open(ROOT + '/data/crop-content.json', encoding='utf-8'))
items = json.load(open(glob.glob(PKG + '/**/mapping*.json', recursive=True)[0], encoding='utf-8'))
items = items['items'] if isinstance(items, dict) else items

lib_refs = set()
for f in glob.glob(ROOT + '/data/library-diseases/*.json'):
    for it in json.load(open(f, encoding='utf-8')).get('d', []):
        p = (it.get('img') or '').split('?')[0]
        if p:
            lib_refs.add(os.path.normpath(p))
amrad_refs = set()
for f in glob.glob(ROOT + '/data/amrad/*.json'):
    for c in json.load(open(f, encoding='utf-8')):
        if isinstance(c, dict):
            for im in (c.get('images') or []):
                amrad_refs.add(os.path.normpath(im.split('?')[0]))

placed = 0
for it in items:
    cid = it['card_id']
    src = PKG + '/' + it['file']
    if not os.path.exists(src):
        continue
    dst = 'images/amrad/%s.webp' % os.path.splitext(os.path.basename(src))[0]
    ent = None
    for k, v in cc.items():
        if not isinstance(v, dict):
            continue
        ent = next((e for e in (v.get('entries') or []) if (e.get('id') or '') == cid), None)
        if ent:
            break
        ent = next((e for e in (v.get('entries') or []) if cid.endswith('-' + (e.get('id') or ''))), None)
        if ent:
            break
    if not ent:
        print('NO CARD', cid)
        continue
    if any((ent.get(s) or '').split('?')[0] == dst for s in SLOTS):
        continue
    free = next((s for s in SLOTS if not ent.get(s)), None)
    if free:
        ent[free] = dst
        ent[free + '_source'] = it['source_line_ar'].strip()
        placed += 1
        print('OK', cid, free, '->', dst)
        continue
    old = (ent.get(SLOTS[0]) or '').split('?')[0]
    for i in range(len(SLOTS) - 1):
        a, b = SLOTS[i], SLOTS[i + 1]
        ent[a] = ent.get(b)
        ent[a + '_source'] = ent.get(b + '_source')
    ent[SLOTS[-1]] = dst
    ent[SLOTS[-1] + '_source'] = it['source_line_ar'].strip()
    placed += 1
    print('REPLACED', cid, old, '->', dst)
    still = any(old == ((x.get(k) or '').split('?')[0])
                for v in cc.values() if isinstance(v, dict)
                for x in (v.get('entries') or [])
                for k in ['img'] + ['img%d' % i for i in range(2, 9)])
    if old and not still and os.path.normpath(old) not in amrad_refs and os.path.normpath(old) not in lib_refs:
        if os.path.exists(ROOT + '/' + old):
            os.remove(ROOT + '/' + old)
            print('   deleted', old)
    else:
        print('   kept (مستخدم في مكان تاني)', old)
json.dump(cc, open(ROOT + '/data/crop-content.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('placed', placed)
