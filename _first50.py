import csv, io

rows = list(csv.DictReader(io.open('/downloads/cross-crop-audit.csv', encoding='utf-8-sig')))
out = []
for i, r in enumerate(rows[:50], 1):
    out.append('%d) %s — %s — %s — %s' % (i, r['crop'], r['entry'], r['image'].split('/')[-1], r['reason']))
io.open('/tmp/first50.txt', 'w', encoding='utf-8').write('\n'.join(out))
print('\n'.join(out[:12]))
print('...')
print('lines:', len(out))
