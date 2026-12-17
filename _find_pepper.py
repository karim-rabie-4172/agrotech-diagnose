#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json

ROOT = '/downloads/hv2'
P = ROOT + '/data/crop-content.json'
cc = json.load(open(P, encoding='utf-8'))
for e in cc['pepper']['entries']:
    imgs = {k: e.get(k) for k in ('img', 'img2', 'img3', 'img4') if e.get(k)}
    s = ' '.join(str(v) for v in imgs.values())
    if 'phytophthora' in s.lower() or 'فيوفثثورا' in s or 'فيتوفثورا' in s:
        print(e['id'], '|', e.get('name_ar'), '|', imgs)
