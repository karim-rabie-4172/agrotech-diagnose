import json, io, re, os, unicodedata

CC = json.load(io.open('data/crop-content.json', encoding='utf-8'))
entries = []
for crop, v in CC.items():
    if not isinstance(v, dict):
        continue
    for e in (v.get('entries') or []):
        if isinstance(e, dict):
            entries.append((crop, e))
print('crop entries:', len(entries))


def norm(s):
    s = unicodedata.normalize('NFKC', str(s or ''))
    s = re.sub(r'[إأآا]', 'ا', s).replace('ى', 'ي').replace('ة', 'ه')
    s = re.sub(r'[^\w\s]', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()


byname = {}
for crop, e in entries:
    img = e.get('img') or ''
    if not img:
        continue
    for nm in (e.get('name_ar'), e.get('name_en'), e.get('scientific')):
        n = norm(nm)
        if n:
            byname.setdefault(n, []).append((crop, e))

tot = hit = 0
examples = []
for s, f in (('HRAC', 'data/groups-hrac.json'), ('FRAC', 'data/groups-frac.json'), ('IRAC', 'data/groups-irac.json')):
    d = json.load(io.open(f, encoding='utf-8'))
    for g in d['groups']:
        have = [x for x in (g.get('images') or []) if os.path.exists('images/weeds/' + x)]
        if have:
            continue
        tot += 1
        tg = (g.get('targets') or {}).get('names_ar') or []
        for t in tg:
            m = byname.get(norm(t))
            if m:
                hit += 1
                if len(examples) < 10:
                    crop, e = m[0]
                    examples.append((s, g['code'], t, crop, e.get('img'), (e.get('img_source') or '')[:60]))
                break
print('groups with no existing image:', tot, '| exact target-name matches:', hit)
for x in examples:
    print('  ', x)
