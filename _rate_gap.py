import io, json

src = io.open('_build_crop_page.py', encoding='utf-8').read()
i = src.index('def active_rate(a):')
j = src.index('def eff_html', i)
ns = {}
exec(src[i:j], ns)
ar = ns['active_rate']

d = json.load(io.open('data/crop-content.json', encoding='utf-8'))
rows = []
for k, cv in d.items():
    if not isinstance(cv, dict):
        continue
    tot = miss = 0
    for e in (cv.get('entries') or []):
        ef = e.get('efficacy')
        if not isinstance(ef, dict):
            continue
        for a in (ef.get('actives') or []):
            if not isinstance(a, dict):
                continue
            tot += 1
            if not ar(a):
                miss += 1
    if tot:
        rows.append((miss, tot, cv.get('name_ar') or k))
rows.sort(key=lambda x: -x[0])
print('crops with actives lacking a rate (miss/total):')
for miss, tot, name in rows[:12]:
    if miss:
        print('  %-22s %3d / %3d' % (name, miss, tot))
print('crops fully covered:', sum(1 for m, t, n in rows if m == 0), 'of', len(rows))
