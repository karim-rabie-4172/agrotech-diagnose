# -*- coding: utf-8 -*-
"""يبني data/tools-calc.json و data/tools-diag.json من بيانات الكروت + صفحات المحاصيل."""
import json, io, os, re

ROOT = os.path.dirname(os.path.abspath(__file__))

def load(p):
    with io.open(os.path.join(ROOT, p), encoding='utf-8') as f:
        return json.load(f)

idx = load('data/amrad/index.json')
calc = {'crops': []}
diag = {'crops': []}

for c in idx['crops']:
    key, ar = c['key'], c['ar']
    cards_p = os.path.join(ROOT, 'data/amrad/%s.json' % key)
    page_p = os.path.join(ROOT, 'amrad-crop-%s.html' % key)
    if not os.path.exists(cards_p):
        continue
    cards = load('data/amrad/%s.json' % key)
    anchors = {}
    if os.path.exists(page_p):
        with io.open(page_p, encoding='utf-8') as f:
            html = f.read()
        for m in re.finditer(r'<article class="am-card" id="([^"]+)" data-name="([^"]*)"', html):
            anchors.setdefault(m.group(2), m.group(1))
    cc, dc = [], []
    for card in cards:
        name = card.get('name') or ''
        imgs = card.get('images') or []
        anchor = anchors.get(name, '')
        img = imgs[0] if imgs else ''
        act = []
        for a in card.get('actives') or []:
            if not isinstance(a, dict):
                continue
            nm = (a.get('actives') or '').strip()
            rate = (a.get('rate') or '').strip()
            if not nm or not rate:
                continue
            act.append([nm, rate, (a.get('phi') or '').strip()])
        if act:
            cc.append({'n': name, 'a': anchor, 'img': img, 'act': act})
        dc.append({'n': name, 'sec': card.get('sec') or '', 'a': anchor, 'img': img,
                   's': (card.get('symptoms') or '').strip()[:340]})
    if cc:
        calc['crops'].append({'key': key, 'ar': ar, 'cards': cc})
    diag['crops'].append({'key': key, 'ar': ar, 'cards': dc})

upd = load('data/amrad.json')['updated']
for obj, name in ((calc, 'tools-calc.json'), (diag, 'tools-diag.json')):
    obj['updated'] = upd
    dst = os.path.join(ROOT, 'data', name)
    with io.open(dst, 'w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, separators=(',', ':'))
    print(name, os.path.getsize(dst) // 1024, 'KB')

print('calc crops', len(calc['crops']), 'cards', sum(len(c['cards']) for c in calc['crops']))
print('diag crops', len(diag['crops']), 'cards', sum(len(c['cards']) for c in diag['crops']))
