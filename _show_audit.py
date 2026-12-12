import csv, io
rows = list(csv.DictReader(io.open('/downloads/cross-crop-audit.csv', encoding='utf-8-sig')))
print('total', len(rows))
for r in rows[:20]:
    print('%-12s %-26s %-44s %s' % (r['crop'], r['entry'][:24], r['image'].split('/')[-1][:42], r['reason'][:100]))
print('--- reason kinds')
from collections import Counter
c = Counter()
for r in rows:
    for part in r['reason'].split(' | '):
        c[part.split(':')[0]] += 1
print(dict(c))
