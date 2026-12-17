#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json, os, glob

ROOT = '/downloads/hv2'
P = ROOT + '/data/crop-content.json'
cc = json.load(open(P, encoding='utf-8'))
for crop in ('pepper', 'cabbage'):
    for e in cc[crop]['entries']:
        imgs = [e.get(k) for k in ('img', 'img2', 'img3', 'img4') if e.get(k)]
        if any('الفيوفثثورا' in (i or '') for i in imgs) or any('leptosphaeria' in (i or '') for i in imgs):
            print(crop, '|', e['id'], '|', imgs)
print('--- library entries mentioning leptosphaeria:')
for f in glob.glob(ROOT + '/data/library-diseases/*.json'):
    d = json.load(open(f, encoding='utf-8'))
    for it in d.get('d', []):
        if 'leptosphaeria' in (it.get('img') or ''):
            print(f.split('/')[-1], it.get('id'), it.get('n'), it.get('img'))
