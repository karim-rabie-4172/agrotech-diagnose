# -*- coding: utf-8 -*-
"""يقسّم data/amrad.json لملفات لكل محصول في data/amrad/ (تستخدمها صفحة الأمراض الخفيفة)."""
import io, json, re, glob, os
ROOT = os.path.dirname(os.path.abspath(__file__))
d = json.load(io.open(os.path.join(ROOT, 'data', 'amrad.json'), encoding='utf-8'))
crop2key = {}
for f in glob.glob(os.path.join(ROOT, 'amrad-crop-*.html')):
    s = io.open(f, encoding='utf-8').read()
    m = re.search(r'<span class="am-b"[^>]*>([^<]+)</span>', s)
    if m:
        crop2key.setdefault(m.group(1).strip(), os.path.basename(f)[len('amrad-crop-'):-len('.html')])
bycrop = {}
for s in d['sections']:
    for c in s['cards']:
        bycrop.setdefault(c['crop'], []).append(c)
index = {'crops': [], 'sections': [s.get('title') for s in d['sections']]}
os.makedirs(os.path.join(ROOT, 'data', 'amrad'), exist_ok=True)
i = 0
for crop, cards in bycrop.items():
    key = crop2key.get(crop)
    if not key:
        key = 'x%02d' % i; i += 1
    counts = {}
    for c in cards:
        counts[c['sec']] = counts.get(c['sec'], 0) + 1
    json.dump(cards, io.open(os.path.join(ROOT, 'data', 'amrad', key + '.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    index['crops'].append({'ar': crop, 'key': key, 'n': len(cards), 'counts': counts})
json.dump(index, io.open(os.path.join(ROOT, 'data', 'amrad', 'index.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('split', len(index['crops']), 'crops,', sum(c['n'] for c in index['crops']), 'cards')
