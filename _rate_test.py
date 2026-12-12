import io, json, os
from PIL import Image

src = io.open('_build_crop_page.py', encoding='utf-8').read()
i = src.index('def active_rate(a):')
j = src.index('def eff_html', i)
ns = {}
exec(src[i:j], ns)
ar = ns['active_rate']

tests = [
    ({'active': 'X', 'dose': {'rate': '50 سم3/100 لتر ماء', 'unit': 'سم3/100 لتر ماء'}}, 'dose only'),
    ({'active': 'X', 'rate': 250, 'unit': 'جم/فدان'}, 'active level only'),
    ({'active': 'X', 'rate': '250 جم/فدان'}, 'active level, unit inside rate'),
    ({'active': 'X', 'dose': {'rate': 187.5, 'unit': 'سم3/فدان'}}, 'numeric rate in dose'),
    ({'active': 'X'}, 'no rate at all'),
]
print('--- active_rate() unit test')
for t, label in tests:
    print('%-28s -> %r' % (label, ar(t)))

# recount on displayed entries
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


shown = with_eff = act = act_rate = 0
for ck, cv in d.items():
    if not isinstance(cv, dict):
        continue
    for e in (cv.get('entries') or []):
        if not (treat(e) and shown_img(e)):
            continue
        shown += 1
        ef = e.get('efficacy') if isinstance(e.get('efficacy'), dict) else None
        acts = [x for x in ((ef or {}).get('actives') or []) if isinstance(x, dict)]
        if not acts:
            continue
        with_eff += 1
        act += len(acts)
        act_rate += sum(1 for a in acts if ar(a))
print('--- live numbers')
print('entries shown %d | with actives %d | actives %d | with a rate %d | without %d'
      % (shown, with_eff, act, act_rate, act - act_rate))
