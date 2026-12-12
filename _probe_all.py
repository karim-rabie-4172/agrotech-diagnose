import json, io

for s, f in [('HRAC', '/downloads/groups-hrac-all-2026-6767aa28.json'),
             ('FRAC', '/downloads/groups-frac-all-2026-c44c88f4.json'),
             ('IRAC', '/downloads/groups-irac-all-2026-70ab7902.json')]:
    d = json.load(io.open(f, encoding='utf-8'))
    gs = d['groups']
    print('==', s, len(gs), 'registered:', sum(1 for g in gs if g.get('registered')))
    print('   top keys:', list(d))
    g = next((x for x in gs if x.get('registered')), gs[0])
    for k, v in g.items():
        print('   %-28s %s' % (k, json.dumps(v, ensure_ascii=False)[:150]))
    break
