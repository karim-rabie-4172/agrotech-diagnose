import json, io

d = json.load(io.open('data/crop-content.json', encoding='utf-8'))
for crop in ('maize', 'wheat', 'cotton', 'rice'):
    cv = d.get(crop)
    if not isinstance(cv, dict):
        continue
    n_eff = n_act = n_dose = n_rate = 0
    for e in cv['entries']:
        ef = e.get('efficacy')
        if isinstance(ef, dict):
            n_eff += 1
            for a in (ef.get('actives') or []):
                if not isinstance(a, dict):
                    continue
                n_act += 1
                if isinstance(a.get('dose'), dict):
                    n_dose += 1
                if str(a.get('rate') or '').strip():
                    n_rate += 1
    print('%-8s entries=%d | with efficacy=%d | actives=%d | dose=%d | active-level rate=%d'
          % (crop, len(cv['entries']), n_eff, n_act, n_dose, n_rate))

# global: how many actives have rate at active level vs in dose
tot = tot_dose = tot_rate = 0
for k, cv in d.items():
    if not isinstance(cv, dict):
        continue
    for e in (cv.get('entries') or []):
        ef = e.get('efficacy')
        if not isinstance(ef, dict):
            continue
        for a in (ef.get('actives') or []):
            if not isinstance(a, dict):
                continue
            tot += 1
            if isinstance(a.get('dose'), dict):
                tot_dose += 1
            if str(a.get('rate') or '').strip():
                tot_rate += 1
print('ALL actives=%d | dose=%d | active-level rate=%d' % (tot, tot_dose, tot_rate))
