#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json

P = '/downloads/hv2/data/crop-content.json'
cc = json.load(open(P, encoding='utf-8'))
fixed = []
for e in cc['eggplant']['entries']:
    if e['id'] == 'لفحه-الفيتوفثيرا':
        e['img3'] = 'images/disease-crops/eggplant-لفحه-الفيتوفثيرا-3.jpg'
        fixed.append(('eggplant', e['id'], e['img2'], e['img3']))
json.dump(cc, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for f in fixed:
    print('fixed', f)
