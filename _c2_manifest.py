import csv, glob, io, json, os

PKG = '/tmp/c2'
csvp = glob.glob(PKG + '/**/manifest.csv', recursive=True)[0]
rows = list(csv.DictReader(io.open(csvp, encoding='utf-8-sig')))
items = []
for r in rows:
    items.append({
        'card_id': 'citrus-' + (r.get('card_name') or '').strip(),
        'crop': (r.get('crop') or '').strip(),
        'name_ar': (r.get('card_name') or '').strip(),
        'slot': (r.get('slot') or '').strip(),
        'file': (r.get('image_file') or r.get('file') or '').strip(),
        'source_line_ar': (r.get('source_line_ar') or '').strip(),
    })
out = PKG + '/manifest.json'
json.dump({'items': items}, io.open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('wrote', out, len(items))
for it in items:
    print(' ', it['card_id'], it['file'])
