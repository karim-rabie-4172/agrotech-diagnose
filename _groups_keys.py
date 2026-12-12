import json, io

for s, f in [('HRAC', '/downloads/groups-hrac-2026-3619cd47.json'),
             ('FRAC', '/downloads/groups-frac-2026-05e91d79.json'),
             ('IRAC', '/downloads/groups-irac-2026-ad7e9dd2.json')]:
    d = json.load(io.open(f, encoding='utf-8'))
    keys = set()
    for g in d['groups']:
        keys |= set(g)
    print('==', s, sorted(keys))
    for k in sorted(keys):
        miss = sum(1 for g in d['groups'] if not g.get(k))
        if miss:
            print('   empty %-28s in %d/%d' % (k, miss, len(d['groups'])))
    print('   meta:', json.dumps(d.get('meta'), ensure_ascii=False)[:300])
    print('   source:', json.dumps(d.get('source'), ensure_ascii=False)[:220])
