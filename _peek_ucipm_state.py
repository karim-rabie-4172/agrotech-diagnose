# -*- coding: utf-8 -*-
"""حالة صور كروت النشرات بعد إعادة القص."""
import glob
import json
import os

for k in ('cucumber', 'citrus', 'garlic', 'cotton'):
    d = json.load(open('data/amrad/%s.json' % k, encoding='utf-8'))
    b = [c for c in d if c.get('bulletin')]
    print(k, 'bulletin', len(b), '| with imgs', sum(1 for c in b if c.get('images')),
          '| total imgs', sum(len(c.get('images') or []) for c in b))
    for c in b[:3]:
        print('   ', c['name'], '->', c.get('images'))
print('--- files:')
for p in sorted(glob.glob('images/amrad/cucumber-cucumber-fusarium*')) + sorted(glob.glob('images/amrad/citrus-*')):
    print('  ', p, os.path.getsize(p) if os.path.exists(p) else 'MISSING')
