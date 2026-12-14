# -*- coding: utf-8 -*-
"""مسح عام: صور مكررة بين كروت + صور عليها نص/رقم/ختم مطبوع."""
import io, json, os, glob

ROOT = os.path.dirname(os.path.abspath(__file__))
# (ملف, (كروب, كارت) يتشال منه بس) — None يعني يتشال من الكارت اللي عليه
REJECT = [
    # مكررة بين كروت مختلفة
    ('images/amrad/amrad-ref-wheat-122-1.webp', ('القمح', 'التبقع البني (Bipolaris) في القمح')),
    ('images/amrad/amrad-ref-wheat-131-1.webp', None),
    ('images/amrad/amrad-ref-wheat-131-2.webp', None),
    ('images/amrad/amrad-ref-wheat-121-3.webp', None),
    ('images/amrad/amrad-g1-cucumber08.webp', None),
    ('images/amrad/amrad-g1-cucumber11.webp', None),
    ('images/amrad/amrad-g2-lettuce-08.webp', None),
    # عليها نص أو رقم أو ختم مطبوع
    ('images/amrad/amrad-chickpea-chickpea-pemv-2.webp', None),
    ('images/amrad/amrad-cucumber-d3.webp', None),
    ('images/amrad/amrad-mango-d1.webp', None),
    ('images/amrad/amrad-ref-cotton-sl10.webp', None),
    ('images/amrad/amrad-ref-cotton-vw19.webp', None),
    ('images/amrad/amrad-ref-cotton-vw21.webp', None),
    ('images/amrad/amrad-ref-cotton-sl8.webp', None),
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
