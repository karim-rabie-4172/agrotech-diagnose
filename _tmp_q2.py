import json
BASE = '/downloads/agrotech-repo/'
d = json.load(open(BASE + 'data/diseases-index.json', encoding='utf-8'))
print('crops', len(d['crops']), 'entries', d['count'])
for c in d['crops']:
    for it in c['items']:
        if not it['kind']:
            print('NOKIND', c['name'], '|', it['name'], '| href', bool(it['href']))
print('first crops:', [c['name'] for c in d['crops']][:12])
print('crop sizes:', [(c['name'], len(c['items'])) for c in d['crops']][:12])
