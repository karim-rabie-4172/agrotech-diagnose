import json, io

d = json.load(io.open('/downloads/groups-hrac-2026-3619cd47.json', encoding='utf-8'))
g = d['groups'][0]
print('group keys:', list(g))
for k, v in g.items():
    s = json.dumps(v, ensure_ascii=False)
    print('  %-32s %s' % (k, s[:160]))
print('--- meta rules:', json.dumps(d['meta'], ensure_ascii=False)[:400])
print('--- image fields across groups')
for g in d['groups'][:4]:
    print(' ', g.get('code'), '|', g.get('image') if 'image' in g else [k for k in g if 'img' in k.lower() or 'photo' in k.lower()])
