import json, io, os
from PIL import Image

d = json.load(io.open('data/crop-content.json', encoding='utf-8'))
cache = {}


def clean(x):
    return (x or '').split('?')[0]


def w(p):
    p = clean(p)
    if not p:
        return 0
    if p in cache:
        return cache[p]
    try:
        with Image.open(p) as im:
            cache[p] = im.size[0]
    except Exception:
        cache[p] = 0
    return cache[p]


def shown_img(e):
    for c in (e.get('img'), e.get('img2'), e.get('img3')):
        if clean(c) and os.path.exists(clean(c)) and w(c) >= 700:
            return True
    for g in (e.get('imgs') or []):
        p = clean(g.get('src') if isinstance(g, dict) else g)
        if p and os.path.exists(p) and w(p) >= 700:
            return True
    return False


def treat(e):
    cc = e.get('control') or {}
    return any((cc.get(k) or '').strip() for k in ('cultural', 'biological', 'chemical')) or bool(e.get('control_extra'))


def rate_of(a):
    d2 = a.get('dose') if isinstance(a.get('dose'), dict) else {}
    r = str(d2.get('rate') or '').strip() or str(a.get('rate') or '').strip()
    return r


shown = 0
act_tot = act_rate = 0
ent_with_eff = ent_eff_allrated = 0
for ck, cv in d.items():
    if not isinstance(cv, dict):
        continue
    for e in (cv.get('entries') or []):
        if not (treat(e) and shown_img(e)):
            continue
        shown += 1
        ef = e.get('efficacy') if isinstance(e.get('efficacy'), dict) else None
        if not ef:
            continue
        acts = [x for x in (ef.get('actives') or []) if isinstance(x, dict)]
        if not acts:
            continue
        ent_with_eff += 1
        n_rate = sum(1 for a in acts if rate_of(a))
        act_tot += len(acts)
        act_rate += n_rate
        if n_rate == len(acts):
            ent_eff_allrated += 1

print('entries shown:', shown, '| of them with efficacy actives:', ent_with_eff)
print('actives total:', act_tot, '| with a rate:', act_rate, '| without a rate:', act_tot - act_rate)
print('entries where every active has a rate:', ent_eff_allrated, 'of', ent_with_eff)
