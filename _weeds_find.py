import json, io

for f in ('data/weeds-species.json', 'data/weeds.json'):
    d = json.load(io.open(f, encoding='utf-8'))
    print('==', f, type(d).__name__, len(d))
    if isinstance(d, dict):
        k = list(d)[0]
        print('   key0:', k, '->', json.dumps(d[k], ensure_ascii=False)[:300])
    else:
        print('   row0:', json.dumps(d[0], ensure_ascii=False)[:300])

# ابحث عن السعد في كل ملفات الحشائش
import re
for f in ('data/weeds-species.json', 'data/weeds.json', 'data/crop-weeds.json'):
    s = io.open(f, encoding='utf-8').read()
    hits = [m.start() for m in re.finditer('السعد|Cyperus|rotundus|الحلفا|Imperata', s)]
    print('==', f, 'hits', len(hits))
    for h in hits[:4]:
        print('   ...', s[max(0, h - 120):h + 160].replace('\n', ' '))
