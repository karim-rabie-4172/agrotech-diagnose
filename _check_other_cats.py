import io, json, re

for f in ('data/extra-pests.json', 'data/crop-dossier.json', 'data/crop-content.json'):
    s = io.open(f, encoding='utf-8').read()
    print('==', f)
    for m in re.finditer('Cyperus', s):
        a = max(0, m.start() - 200)
        seg = s[a:m.start() + 200].replace('\n', ' ')
        if 'نجيل' in seg or 'cat' in seg or 'kind' in seg:
            print('   ...', seg[-320:])
