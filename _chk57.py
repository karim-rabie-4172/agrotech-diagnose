import glob, json, os

items = json.load(open(glob.glob('/tmp/p57/**/mapping*.json', recursive=True)[0], encoding='utf-8'))
items = items['items'] if isinstance(items, dict) else items
cc = json.load(open('/downloads/hv2/data/crop-content.json', encoding='utf-8'))
allslots = set()
for k, v in cc.items():
    if not isinstance(v, dict):
        continue
    for e in v.get('entries', []):
        for s in ['img'] + ['img%d' % i for i in range(2, 9)]:
            p = (e.get(s) or '').split('?')[0]
            if p:
                allslots.add(os.path.basename(p))
miss = []
for it in items:
    b = os.path.splitext(os.path.basename(it['file']))[0] + '.webp'
    if b not in allslots:
        miss.append((it['card_id'], b))
print('manifest', len(items), 'not on any card:', len(miss))
for m in miss[:8]:
    print(' ', m)
