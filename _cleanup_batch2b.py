# -*- coding: utf-8 -*-
"""مراجعة توافق المحصول — تكملة دفعة ٢: صور مش محصول الكارت أو مش أعراضه."""
import io, json, os, glob
ROOT = os.path.dirname(os.path.abspath(__file__))
REJECT = [
    ('images/amrad/amrad-pepper-x53.webp', None),          # كولاج طماطم + فلفل + تربة
    ('images/amrad/amrad-persimmon-p174.webp', None),      # ورقة مسننة مش كاكا ومش بياض دقيقي
    ('images/amrad/amrad-persimmon-p177.webp', None),      # درنة بطاطس على كارت الكاكا
    ('images/amrad/amrad-persimmon-p178.webp', None),      # ثمار برقوق على كارت الكاكا
    ('images/amrad/amrad-plum-p36.webp', None),            # بلوبيري على كارت البرقوق
    ('images/amrad/amrad-plum-p37.webp', None),            # بلوبيري على كارت البرقوق
    ('images/amrad/amrad-potato-d3.webp', None),           # شريحة درنة بتقرح حلقي مش ندوة متأخرة
    ('images/amrad/amrad-plum-p38.webp', None),            # ورقة خضرا مفلطحة مفيش عليها صدأ
]
d = json.load(io.open(os.path.join(ROOT, 'data', 'amrad.json'), encoding='utf-8'))
removed = []
for path, only in REJECT:
    for sec in d['sections']:
        for c in sec['cards']:
            ims = c.get('images') or []
            if path not in ims:
                continue
            if only and (c['crop'], c['name']) != only:
                continue
            c['images'] = [x for x in ims if x != path]
            if not c['images']:
                c['img_src'] = ''
            removed.append((c['crop'], c['name'], os.path.basename(path)))
json.dump(d, io.open(os.path.join(ROOT, 'data', 'amrad.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('removed', len(removed))
for r in removed:
    print(' -', r[0], '|', r[1], '|', r[2])
