import json, io, glob, re, subprocess
from collections import Counter

ws = json.load(io.open('data/weeds-species.json', encoding='utf-8'))
print('weeds-species keys:', list(ws))
sp = None
for k, v in ws.items():
    if isinstance(v, list):
        sp = v
        print('list key:', k, 'len', len(v))
if sp is None:
    sp = ws.get('species') or []
print('sample:', json.dumps(sp[0], ensure_ascii=False)[:200] if sp else 'none')
print('cats:', Counter(x.get('cat') for x in sp if isinstance(x, dict)))

print('--- species whose latin starts with a Cyperaceae genus')
CYP = ('Cyperus', 'Scirpus', 'Schoenoplectus', 'Eleocharis', 'Fimbristylis', 'Bolboschoenus')
for x in sp:
    if isinstance(x, dict):
        la = str(x.get('latin') or '')
        if la.split()[0] in CYP if la else False:
            print('  %-14s %-30s cat=%s' % (x.get('ar'), la, x.get('cat')))
print('--- grass species sample (Poaceae)')
for x in sp:
    if isinstance(x, dict) and str(x.get('latin') or '').split()[:1] and str(x.get('latin')).split()[0] in ('Imperata', 'Cynodon', 'Sorghum', 'Digitaria', 'Echinochloa'):
        print('  %-14s %-30s cat=%s' % (x.get('ar'), x.get('latin'), x.get('cat')))

print('--- builders that use the weed cat')
out = subprocess.run(['bash', '-c', "grep -ln 'نجيلية' *.py | head -10"], capture_output=True, text=True).stdout
print(out)
