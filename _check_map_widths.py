import json, io, os
from PIL import Image
m = json.load(io.open('data/group-image-map.json', encoding='utf-8'))
small = []
for k, v in m.items():
    p = str(v['src']).split('?')[0]
    try:
        w = Image.open(p).size[0]
    except Exception:
        w = 0
    if w < 700:
        small.append((k, w, p.split('/')[-1][:40]))
print('mapped:', len(m), '| under 700px:', len(small))
for x in small[:12]:
    print('  ', x)
