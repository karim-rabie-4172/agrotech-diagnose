import io, json

p = 'data/crop-content.json'
d = json.load(io.open(p, encoding='utf-8'))
changed = []
for ck, cv in d.items():
    if not isinstance(cv, dict):
        continue
    for e in (cv.get('entries') or []):
        if not isinstance(e, dict):
            continue
        if str(e.get('scientific') or '').strip() != 'Cyperus rotundus':
            continue
        for f in ('symptoms', 'differ', 'timing'):
            v = e.get(f)
            if isinstance(v, str) and 'من نوع «نجيلية»' in v:
                e[f] = v.replace('من نوع «نجيلية»', 'من نوع «سعدية» (عائلة Cyperaceae، مش من النجيليات)')
                changed.append((ck, e.get('id'), f))
json.dump(d, io.open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('symptom text fixed:', len(changed))
for c in changed[:8]:
    print('  ', c)
