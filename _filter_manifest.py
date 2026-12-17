#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يستبعد بنود كارت واحد من مانيفست قبل التركيب."""
import json, glob, sys, io

pkg, out, skip_id = sys.argv[1], sys.argv[2], sys.argv[3]
f = glob.glob(pkg + '/**/mapping*.json', recursive=True) + glob.glob(pkg + '/**/manifest.json', recursive=True)
d = json.load(io.open(f[0], encoding='utf-8'))
items = d['items'] if isinstance(d, dict) and 'items' in d else d
kept = [it for it in items if (it.get('id') or '') != skip_id]
dropped = len(items) - len(kept)
json.dump({'items': kept}, io.open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('kept', len(kept), 'dropped', dropped)
