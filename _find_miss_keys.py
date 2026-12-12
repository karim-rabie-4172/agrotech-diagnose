import json, io, re, os
CROPS = json.load(io.open('data/crops.json', encoding='utf-8'))
keys = {c['key'] for c in CROPS}
miss = set()
for f in os.listdir('pdf'):
    m = re.match(r'(.+?)-guide-\d+\.pdf$', f)
    if m and m.group(1) not in keys:
        miss.add(m.group(1))
    m2 = re.match(r'spray-card-(.+)\.pdf$', f)
    if m2 and m2.group(1) not in keys:
        miss.add(m2.group(1))
print(sorted(miss))
