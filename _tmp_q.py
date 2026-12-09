import json
BASE = '/downloads/agrotech-repo/'
d = json.load(open(BASE + 'data/diseases-index.json', encoding='utf-8'))
nok, noa = [], []
for c in d['crops']:
    for it in c['items']:
        if not it['kind']:
            nok.append((c['name'], it['name']))
        if not it['actives']:
            noa.append((c['name'], it['name']))
print('no kind', len(nok))
for x in nok[:40]:
    print('  ', x[1])
print('no actives', len(noa))
for x in noa[:25]:
    print('  ', x[0], '|', x[1])
print('crop count', len(d['crops']), 'entries', d['count'])
print('per crop max', max((len(c['items']), c['name']) for c in d['crops']))
