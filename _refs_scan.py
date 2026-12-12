import json, io
from collections import Counter

d = json.load(io.open('data/credits.json', encoding='utf-8'))
c = Counter()
for k, v in d.items():
    if isinstance(v, dict):
        a = str(v.get('artist') or '').strip()
        c[a] += 1
for a, n in c.most_common(15):
    print(n, '|', a[:90])

# distinct img_source names in the content
d2 = json.load(io.open('data/crop-content.json', encoding='utf-8'))
s = Counter()
for ck, cv in d2.items():
    if not isinstance(cv, dict):
        continue
    for e in (cv.get('entries') or []):
        v = str(e.get('img_source') or '').strip()
        if v:
            s[v.split('—')[0].split('/')[0].strip()[:60]] += 1
print('--- img_source heads')
for a, n in s.most_common(15):
    print(n, '|', a)
