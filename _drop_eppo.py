#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يشيل صور محددة من الكروت (crop-content) + يمسح الملف لو مش مستخدم في أي حتة تانية."""
import json, io, os, glob, sys, re

ROOT = '/downloads/hv2'
targets = set(json.load(io.open(sys.argv[1], encoding='utf-8')).keys())
SLOTS = ['img'] + ['img%d' % i for i in range(2, 7)]

cc = json.load(io.open(ROOT + '/data/crop-content.json', encoding='utf-8'))
removed = []
for crop, v in cc.items():
    if not isinstance(v, dict):
        continue
    for e in v.get('entries') or []:
        hit = True
        while hit:
            hit = False
            for i, s in enumerate(SLOTS):
                val = e.get(s)
                if val and val in targets:
                    removed.append((crop, e.get('id'), s, val))
                    # compact: shift following slots up
                    for j in range(i, len(SLOTS) - 1):
                        e[SLOTS[j]] = e.get(SLOTS[j + 1])
                        if e.get(SLOTS[j + 1] + '_source'):
                            e[SLOTS[j] + '_source'] = e[SLOTS[j + 1] + '_source']
                        else:
                            e.pop(SLOTS[j] + '_source', None)
                    e[SLOTS[-1]] = None
                    e.pop(SLOTS[-1] + '_source', None)
                    hit = True
                    break
        # normalize: drop None tails
        for s in SLOTS:
            if e.get(s) is None:
                e.pop(s, None)
            if not e.get(s):
                e.pop(s + '_source', None)
json.dump(cc, io.open(ROOT + '/data/crop-content.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# delete files that are no longer referenced anywhere
def still_ref(fn):
    base = os.path.basename(fn)
    for f in glob.glob(ROOT + '/data/**/*.json', recursive=True) + glob.glob(ROOT + '/*.html') + glob.glob(ROOT + '/data/*.js'):
        try:
            t = io.open(f, encoding='utf-8', errors='replace').read()
        except Exception:
            continue
        if base in t:
            return f
    return None

for crop, cid, slot, fn in removed:
    p = ROOT + '/' + fn
    ref = still_ref(fn)
    if ref:
        print('KEPT-FILE', fn, 'still in', ref)
    elif os.path.exists(p):
        os.remove(p)
        print('DELETED', fn)
print('removed slots:', len(removed))
for r in removed:
    print('  ', r)
