import csv, io, json
from collections import Counter

rows = list(csv.DictReader(io.open('/downloads/cross-crop-audit.csv', encoding='utf-8-sig')))
rule = Counter()
strict = []
for r in rows:
    parts = r['reason'].split(' | ')
    kinds = set(p.split(':')[0] for p in parts)
    rule.update(kinds)
    # الاشتباه القوي: اسم الملف أو الكريدت بيسمّي محصول تاني
    if ('اسم الملف فيه' in kinds) or ('الكريدت/الكابشن بيذكر' in kinds):
        strict.append(r)

print('all flagged:', len(rows))
print('by rule:', dict(rule))
print('strict (file name or credit names another crop):', len(strict))

# توزيع القوي حسب نوع المدخل (مرض/حشرة/حشيشة)
d = json.load(io.open('data/crop-content.json', encoding='utf-8'))
kind = {}
for ck, cv in d.items():
    if not isinstance(cv, dict):
        continue
    for e in (cv.get('entries') or []):
        kind['%s|%s' % (ck, e.get('id'))] = (e.get('kind') or '')
kc = Counter()
for r in strict:
    kc[kind.get('%s|%s' % (r['crop_key'], r['entry_id']), '?')] += 1
print('strict by kind:', dict(kc))
for r in strict[:15]:
    print('  %-12s %-24s %-40s %s' % (r['crop'], r['entry'][:22], r['image'].split('/')[-1][:38], r['reason'][:90]))
json.dump([{'crop': r['crop_key'], 'id': r['entry_id'], 'reason': r['reason']} for r in strict],
          io.open('/tmp/strict_flags.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
