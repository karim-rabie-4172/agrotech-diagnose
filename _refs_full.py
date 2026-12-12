import json, io
from collections import Counter

d2 = json.load(io.open('data/crop-content.json', encoding='utf-8'))
full = Counter()
for ck, cv in d2.items():
    if not isinstance(cv, dict):
        continue
    for e in (cv.get('entries') or []):
        v = str(e.get('img_source') or '').strip()
        if v:
            full[v] += 1
print('--- top full img_source strings')
for a, n in full.most_common(18):
    print(n, '|', a[:150])

# أي نص فيه كلمة كتاب أو دليل أو مرجع
print('--- lines mentioning a book')
seen = set()
for a, n in full.most_common(400):
    if any(t in a for t in ('كتاب', 'دليل', 'Guide', 'Compendium', 'Field', 'Manual', 'Bulletin')):
        if a[:70] in seen:
            continue
        seen.add(a[:70])
        print(n, '|', a[:150])
