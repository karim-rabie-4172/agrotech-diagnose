import io, json, csv

d = json.load(io.open('data/crop-content.json', encoding='utf-8'))
kind = {}
for ck, cv in d.items():
    if not isinstance(cv, dict):
        continue
    for e in (cv.get('entries') or []):
        kind['%s|%s' % (ck, (e.get('id') or '').strip())] = (e.get('kind') or '')

DISEASE = ('مرض', 'فيروس', 'بكتيري', 'نقص', 'اضطراب')
rows = list(csv.DictReader(io.open('/downloads/cross-crop-audit.csv', encoding='utf-8-sig')))

A = set()  # القاعدة القديمة: اسم الملف أو الكريدت
B = set()  # القاعدة الجديدة: أي اشتباه + نوعه مرض
for r in rows:
    key = '%s|%s' % (r['crop_key'], r['entry_id'])
    parts = r['reason'].split(' | ')
    kinds = set(p.split(':')[0] for p in parts)
    if ('اسم الملف فيه' in kinds) or ('الكريدت/الكابشن بيذكر' in kinds):
        A.add(key)
    k = kind.get(key, '')
    if any(t in (k or '') for t in DISEASE):
        B.add(key)

print('old rule (A):', len(A), '| new rule (B):', len(B))
print('restored (in A, not in B):', len(A - B), '-> kinds:', sorted({kind.get(k, '?') for k in (A - B)}))
print('newly flagged (in B, not in A):', len(B - A))
