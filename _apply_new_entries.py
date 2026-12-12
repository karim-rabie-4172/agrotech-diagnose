# -*- coding: utf-8 -*-
"""يدمج المداخل الجديدة ويحدّد خريطة صفحات الأمراض (رقم الصفحة → id المدخل)."""
import json, io, sys

CONTENT = json.load(io.open('data/crop-content.json', encoding='utf-8'))

MAP = {
 'lettuce': {1:'موت-البادرات-الخس', 2:'البياض-الزغبي-الخس', 3:'العفن-الرمادي-الخس', 4:'التصلب-الابيض-الخس',
             5:'اعفان-الجذور-الخس', 6:'اللفحة-السفلية-الخس', 7:'التبقع-الورقي-الخس', 8:'العفن-البكتيري-الطري-الخس',
             9:'فيروسات-الخس', 10:'الحرق-الطرفي-الخس'},
 'zucchini': {1:'موت-البادرات-الكوسة', 2:'البياض-الدقيقي-في-الكوسة', 3:'البياض-الزغبي-في-الكوسة', 4:'اللفحة-الصمغية-الكوسة',
              5:'الأنثراكنوز-في-الكوسة', 6:'العفن-الطري-الكوسة', 7:'التصلب-الابيض-الكوسة', 8:'اعفان-الجذور-الكوسة',
              9:'فيروسات-الكوسة', 10:'عفن-طرف-الثمرة-الكوسة'},
 'eggplant': {1:'موت-البادرات-الباذنجان', 2:'verticillium_wilt', 3:'الذبول-الفيوزاريومي-الباذنجان', 4:'عفن-الثمار-الفوموبسيسي-في-الباذنجان',
              5:'اللفحة-المبكرة-الباذنجان', 6:'البياض-الدقيقي-الباذنجان', 7:'العفن-الرمادي-الباذنجان', 8:'اعفان-الجذور-الباذنجان',
              9:'bacterial_wilt', 10:'فيروسات-الباذنجان'},
 'cucumber': {1:'اعفان-الجذور-وموت-البادرات', 2:'البياض-الزغبي', 3:'البياض-الدقيقي', 4:'لفحه-الساق-الصمغيه',
              5:'الأنثراكنوز-في-الخيار', 6:'العفن-الرمادي-علي-الخيار', 7:'التبقع-الزاوي-في-الخيار', 8:'الذبول-الفيوزاريومي-الخيار',
              9:'اعفان-الثم-ار-الافه-الفطريات', 10:'فيروسات-القرعيات'},
}

NEW = {}
for mod, crop in (('_new_lettuce','lettuce'), ('_new_zucchini','zucchini'), ('_new_eggplant','eggplant'), ('_new_cucumber','cucumber')):
    m = __import__(mod)
    NEW[crop] = getattr(m, 'E')
    if hasattr(m, 'P'):
        NEW.setdefault('_P', {}).update(m.P)

added = []
for crop, ents in NEW.items():
    if crop == '_P':
        continue
    cur = CONTENT[crop]['entries']
    have = {e['id'] for e in cur}
    for e in ents:
        if e['id'] in have:
            continue
        cur.append(e)
        added.append((crop, e['id'], e['name_ar']))

# مستحضرات 2026 على المداخل الموجودة
P = NEW['_P']
for crop, key, pid in (('cucumber','البياض-الزغبي','البياض-الزغبي'), ('cucumber','البياض-الدقيقي','البياض-الدقيقي'),
                       ('cucumber','اعفان-الجذور-وموت-البادرات','اعفان-الجذور-وموت-البادرات'),
                       ('cucumber','اعفان-الثم-ار-الافه-الفطريات','اعفان-الثم-ار-الافه-الفطريات')):
    for e in CONTENT[crop]['entries']:
        if e['id'] == pid:
            e['products'] = P[key]
            e['products_note'] = 'المستحضرات دي من توصيات لجنة المبيدات 2026 (أرقام الصفحات في الجدول).'
            print('products set:', crop, pid, len(e['products']))

import importlib
z = importlib.import_module('_new_zucchini')
for e in CONTENT['zucchini']['entries']:
    if e['id'] == 'البياض-الدقيقي-في-الكوسة':
        e['products'] = z.POWDERY_ZUC
        e['products_note'] = 'المستحضرات دي من توصيات لجنة المبيدات 2026 ص 143.'
        print('products set: zucchini powdery', len(e['products']))

json.dump(CONTENT, io.open('data/crop-content.json','w',encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump({c:{str(k):v for k,v in d.items()} for c,d in MAP.items()}, io.open('data/disease-page-map.json','w',encoding='utf-8'), ensure_ascii=False, indent=1)

# تحقق: كل صفحة ليها مدخل
for crop, d in MAP.items():
    ids = {e['id'] for e in CONTENT[crop]['entries']}
    for n, eid in d.items():
        if eid not in ids:
            print('MISSING', crop, n, eid)
print('added', len(added))
for a in added: print('  +', a[0], a[1], a[2])
for crop in ('lettuce','zucchini','eggplant','cucumber'):
    print(crop, 'entries now', len(CONTENT[crop]['entries']))
