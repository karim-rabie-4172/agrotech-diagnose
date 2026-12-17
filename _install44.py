#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""مركّب دفعة ٤٤: card_id ممكن يكون id في crop-content أو crop_key-index في amrad."""
import glob, json, os, re, sys
from PIL import Image

ROOT = '/downloads/hv2'
PKG = sys.argv[1] if len(sys.argv) > 1 else '/tmp/p44'
MAX = 6
SLOTS = ['img'] + ['img%d' % i for i in range(2, MAX + 1)]

items = json.load(open(glob.glob(PKG + '/**/mapping*.json', recursive=True)[0], encoding='utf-8'))
items = items['items'] if isinstance(items, dict) else items

cc = json.load(open(ROOT + '/data/crop-content.json', encoding='utf-8'))
amrad = {}
ok = 0
for it in items:
    cid = it['card_id']
    crop = cid.split('-')[0] if '-' in cid else (it.get('crop') or '')
    m = re.match(r'^(.*)-(\d+)$', cid)
    src = PKG + '/' + it['file']
    if not os.path.exists(src):
        print('MISSING', src); continue
    dst = 'images/amrad/%s.webp' % os.path.splitext(os.path.basename(src))[0]
    with Image.open(src) as im:
        print('  %-38s %s' % (cid[:36], im.size))
        im.convert('RGB').save(ROOT + '/' + dst, 'WEBP', quality=84, method=6)

    # 1) amrad؟
    if m:
        ck, idx = m.group(1), int(m.group(2)) - 1
        p = ROOT + '/data/amrad/%s.json' % ck
        if os.path.exists(p):
            if ck not in amrad:
                amrad[ck] = json.load(open(p, encoding='utf-8'))
            cards = amrad[ck]
            if 0 <= idx < len(cards):
                c = cards[idx]
                c.setdefault('images', []).append(dst)
                c.setdefault('img_srcs', []).append(it['source_line_ar'].strip())
                c.setdefault('img_licenses', []).append(it.get('license', ''))
                c['img_src'] = c['img_srcs'][0]
                ok += 1
                print('OK amrad', ck, c['name'], '->', dst, len(c['images']), 'imgs')
                continue
    # 2) crop-content
    ent = None
    for k, v in cc.items():
        if not isinstance(v, dict):
            continue
        ent = next((e for e in (v.get('entries') or []) if (e.get('id') or '') == cid), None)
        if ent is None and '-' in cid:
            short = cid.split('-', 1)[1]
            ent = next((e for e in (v.get('entries') or []) if (e.get('id') or '') == short), None)
        if ent:
            break
    if not ent:
        print('NO CARD', cid); continue
    free = next((s for s in SLOTS if not ent.get(s)), None)
    if not free:
        print('FULL', cid); continue
    ent[free] = dst
    ent[free + '_source'] = it['source_line_ar'].strip()
    ok += 1
    print('OK page', cid, free, '->', dst)

json.dump(cc, open(ROOT + '/data/crop-content.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for ck, cards in amrad.items():
    json.dump(cards, open(ROOT + '/data/amrad/%s.json' % ck, 'w', encoding='utf-8'), ensure_ascii=False)
print('installed', ok, 'of', len(items))
