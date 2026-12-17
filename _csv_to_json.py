#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يحوّل manifest.csv (بصيغة card_name/crop/slot/image_file) لملف JSON ويعمل حزمة تركيب."""
import csv, glob, io, json, os, shutil, sys

pkg = sys.argv[1]
csvp = glob.glob(pkg + '/**/manifest.csv', recursive=True)[0]
rows = list(csv.DictReader(io.open(csvp, encoding='utf-8-sig')))
items = []
for r in rows:
    items.append({
        'crop': (r.get('crop') or '').strip(),
        'card_name_ar': (r.get('card_name') or r.get('card_name_ar') or '').strip(),
        'slot': (r.get('slot') or '').strip(),
        'file': (r.get('image_file') or r.get('file') or '').strip(),
        'source_line_ar': (r.get('source_line_ar') or '').strip(),
    })
out = os.path.join(pkg, 'manifest.json')
json.dump({'items': items}, io.open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('wrote', out, len(items), 'items')
for it in items:
    print('  ', it['crop'], '|', it['card_name_ar'], '|', it['slot'])
