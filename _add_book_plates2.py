#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""دفعة ٢ — صور كتاب «أمراض النبات» (كلية الزراعة، جامعة عين شمس).

بيضيف صورة الكتاب لكل كارت في data/amrad/<crop>.json، مع سطر المصدر
واسم الصورة في نفس مصفوفات الكارت الموجودة (images / img_srcs / img_licenses).

التشغيل من جذر المستودع:  python3 _add_book_plates1.py
آمن يتشغّل أكتر من مرة: لو الصورة متضافة قبل كده بيتخطاها.
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ITEMS = json.load(open(os.path.join(HERE, 'crop-book-plates-2.json'), encoding='utf-8'))
DATA = 'data/amrad'

def norm(s):
    return (s or '').strip()

added = skipped = 0
missing = []
for it in ITEMS:
    path = os.path.join(DATA, it['crop_key'] + '.json')
    if not os.path.exists(path):
        missing.append(it['crop_key']); continue
    cards = json.load(open(path, encoding='utf-8'))
    card = None
    i = it['card_index']
    if 0 <= i < len(cards) and norm(cards[i].get('name')) == norm(it['card_name']):
        card = cards[i]
    else:
        for c in cards:
            if norm(c.get('name')) == norm(it['card_name']):
                card = c; break
    if card is None:
        missing.append(f"{it['crop_key']} :: {it['card_name']}"); continue

    imgs = card.setdefault('images', [])
    srcs = card.setdefault('img_srcs', [])
    lics = card.setdefault('img_licenses', [])
    while len(srcs) < len(imgs): srcs.append('')
    while len(lics) < len(imgs): lics.append('')

    if it['image'] in imgs:
        skipped += 1; continue

    imgs.append(it['image'])
    srcs.append(it['source'])
    lics.append(it.get('license', ''))
    if not norm(card.get('img_src')):
        card['img_src'] = it['source']
    added += 1

    with open(path, 'w', encoding='utf-8') as f:
        json.dump(cards, f, ensure_ascii=False, indent=1)
        f.write('\n')

print(f'اتضاف {added} صورة، اتخطى {skipped}')
if missing:
    print('مش لاقي كروت:')
    for m in missing: print('  -', m)
    sys.exit(1)
