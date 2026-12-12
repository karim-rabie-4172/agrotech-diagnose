import io, json, csv

d = json.load(io.open('data/crop-content.json', encoding='utf-8'))
kind = {}
for ck, cv in d.items():
    if not isinstance(cv, dict):
        continue
    for e in (cv.get('entries') or []):
        kind['%s|%s' % (ck, (e.get('id') or '').strip())] = (e.get('kind') or '')

DISEASE = ('مرض', 'فيروس', 'بكتيري', 'نقص', 'اضطراب')


def is_disease(k):
    k = k or ''
    return any(t in k for t in DISEASE)


rows = list(csv.DictReader(io.open('/downloads/cross-crop-audit.csv', encoding='utf-8-sig')))
flags = {}
skipped_kind = {}
for r in rows:
    key = '%s|%s' % (r['crop_key'], r['entry_id'])
    k = kind.get(key, '')
    if is_disease(k):
        flags[key] = (k + ' — ' + r['reason'])
    else:
        skipped_kind[k] = skipped_kind.get(k, 0) + 1

json.dump(flags, io.open('data/hidden-crosscrop.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('hidden now:', len(flags), '| left visible (pest/weed kinds):', dict(skipped_kind))

from collections import Counter
c = Counter()
for key in flags:
    ck = key.split('|')[0]
    cv = d.get(ck) or {}
    c[cv.get('name_ar') or ck] += 1
print('top crops that lose entries:', c.most_common(10))
