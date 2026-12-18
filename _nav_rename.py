# -*- coding: utf-8 -*-
"""Point every internal link in preview2/b at a page the live site really has,
and rename the new-design files to those same real URLs so the preview resolves
locally exactly as it will in production.

No live URL is changed: the new design simply adopts the existing filenames.
"""
import os, re, glob

OUT = '/downloads/hv2/preview2/b'

MAP = {
    'home.html': 'index.html',
    'contact.html': 'shop-contact.html',
    'nutrition.html': 'fert.html',
    'tomato.html': 'tomato-diseases.html',
    'potato.html': 'potato-diseases.html',
    'wheat.html': 'wheat-diseases.html',
    'citrus.html': 'citrus-diseases.html',
    'cucumber.html': 'cucumber-diseases.html',
    'grapes.html': 'grape-diseases.html',
    'mango.html': 'mango-diseases.html',
    'corn.html': 'crop-maize.html',
    'cotton.html': 'crop-cotton.html',
    'eggplant.html': 'crop-eggplant.html',
    'faba.html': 'crop-faba.html',
    'onion.html': 'crop-onion.html',
    'pepper.html': 'crop-pepper.html',
    'rice.html': 'crop-rice.html',
    'strawberry.html': 'crop-strawberry.html',
    'olive.html': 'crop-olive.html',
    'banana.html': 'crop-banana.html',
    'beet.html': 'crop-sugarbeet.html',
    'guava.html': 'crop-guava.html',
    'palm.html': 'crop-datepalm.html',
    'pomegranate.html': 'crop-pomegranate.html',
    'sugarcane.html': 'crop-sugarcane.html',
}

# long names first so 'banana.html' never eats 'banana-diseases.html' etc.
KEYS = sorted(MAP, key=len, reverse=True)


def relink(text):
    for k in KEYS:
        text = text.replace('"%s"' % k, '"%s"' % MAP[k])
        text = text.replace("'%s'" % k, "'%s'" % MAP[k])
    return text


files = sorted(glob.glob(OUT + '/*.html'))
changed = 0
for f in files:
    s = open(f, encoding='utf-8').read()
    n = relink(s)
    if n != s:
        open(f, 'w', encoding='utf-8').write(n)
        changed += 1

# now rename the files themselves
renamed = []
for old, new in MAP.items():
    src, dst = os.path.join(OUT, old), os.path.join(OUT, new)
    if os.path.exists(src):
        if os.path.exists(dst):
            print('SKIP (target exists):', old, '->', new)
            continue
        os.rename(src, dst)
        renamed.append((old, new))

print('files relinked:', changed, 'of', len(files))
print('files renamed:', len(renamed))
for a, b in renamed:
    print('  ', a, '->', b)
print('now on disk:', len(glob.glob(OUT + '/*.html')), 'html files')
