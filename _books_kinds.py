import os, re
from collections import Counter

c = Counter()
ex = {}
for root, dirs, fs in os.walk('.'):
    if any(x in root for x in ('.git', 'node_modules', '_site')):
        continue
    for f in fs:
        if not f.lower().endswith(('.pdf', '.zip')):
            continue
        p = os.path.join(root, f).replace('./', '')
        b = os.path.basename(p)
        if b.startswith('section-'):
            k = 'section'
        elif b.startswith('pest-'):
            k = 'pest'
        elif re.search(r'-guide-\d+\.pdf$', b):
            k = 'guide'
        elif '/zips/' in p:
            k = 'zip'
        elif b.startswith(('book', 'vegetables', 'field')):
            k = 'bigbook'
        else:
            k = 'other:' + re.sub(r'[0-9]+', 'N', b).split('-')[0][:14]
        c[k] += 1
        ex.setdefault(k, p)
for k, v in c.most_common(14):
    print('%-26s %4d  e.g. %s' % (k, v, ex[k]))
