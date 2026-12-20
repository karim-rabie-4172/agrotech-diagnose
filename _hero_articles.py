# -*- coding: utf-8 -*-
"""Give each article a hero photo that matches its own topic."""
import glob, os, re
from PIL import Image

POOL = []
for d in ('images/amrad', 'images/def', 'images/heroes', 'images/weeds', 'images/groups', 'images/gallery'):
    if not os.path.isdir(d): continue
    for f in os.listdir(d):
        if os.path.splitext(f)[1].lower() not in ('.jpg', '.jpeg', '.png', '.webp'): continue
        p = os.path.join(d, f)
        try:
            w, h = Image.open(p).size
        except Exception:
            continue
        if w >= 900 and w > h:
            POOL.append((w, h, p, f.lower()))

TOKENS = ['aphid','mite','thrips','whitefly','tuta','borer','worm','snail','nematode','mealybug','scale',
          'nitrogen','phosphor','potassium','magnesium','calcium','iron','zinc','boron','manganese','deficien',
          'tomato','potato','wheat','maize','cotton','rice','citrus','grape','mango','olive','datepalm','strawberry',
          'cucumber','pepper','eggplant','onion','garlic','banana','faba','beans','peanut','sesame','sunflower',
          'powdery','mildew','blight','rust','rot','spot','wilt','smut','mosaic','virus','bacteri','fung',
          'acaricide','insecticide','herbicide','fertil','amino','humic','seaweed','pheromone','biocontrol','sulfur','sulphur']

FALLBACK = [
    (('acaricide','insecticide','thuringiensis','biocontrol','pheromone','trap','mite','pest'),
     ['mite','aphid','thrips','worm','moth','beetle','mealybug','scale']),
    (('fungicide','fungi','blight','mildew','rot','spot','canker','smut','rust','frac','copper','azole','strobilurin','cymoxanil','famoxadone','botrytis','oidium','downy','powdery','actives','active'),
     ['spot','blight','mildew','rot','rust','smut']),
    (('herbicide','weed'), ['images/weeds/']),
    (('fertil','nitrate','ammonium','amino','humic','seaweed','nutrient','potassium','phosph','sulfur','sulphur','calcium','magnesium','iron','zinc','boron'),
     ['deficien','nitrogen','images/def/','magnesium','iron','zinc']),
    (('soil','compost','organic','mulch','irrigation','water'), ['images/heroes/wheat','images/heroes/maize']),
]

def best_for(slug):
    s = slug.lower()
    for t in TOKENS:
        if t in s:
            cands = [c for c in POOL if t in c[3]]
            if cands:
                cands.sort(reverse=True)
                return cands[0][2]
    for keys, wants in FALLBACK:
        if any(k in s for k in keys):
            for w in wants:
                cands = [c for c in POOL if w in c[2].lower()]
                if cands:
                    cands.sort(reverse=True)
                    return cands[0][2]
    return None

changed = 0; kept = 0; misses = []
for f in sorted(glob.glob('article-*.html')):
    h = open(f, encoding='utf-8', errors='ignore').read()
    if '<html' not in h: continue
    m = re.search(r'(<section class="ph-hero[^>]*style=["\'][^"\']*url\([\'"]?)([^\'")]+)([\'"]?\))', h)
    if not m:
        continue
    img = best_for(os.path.basename(f)[8:-5])
    if not img:
        kept += 1; misses.append(f); continue
    if img == m.group(2):
        kept += 1; continue
    h = h[:m.start(2)] + img + h[m.end(2):]
    open(f, 'w', encoding='utf-8').write(h)
    changed += 1
print('changed', changed, 'kept', kept, 'no match:', len(misses))
for x in misses[:8]: print('  miss', x)
