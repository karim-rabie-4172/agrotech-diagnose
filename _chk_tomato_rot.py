import json
cc = json.load(open('/downloads/hv2/data/crop-content.json', encoding='utf-8'))
for e in cc['tomato']['entries']:
    if 'اعفان' in e['id'] or 'أعفان' in (e.get('name_ar') or ''):
        print(e['id'], '|', e.get('name_ar'))
        for k in ['img'] + ['img%d' % i for i in range(2, 9)]:
            if e.get(k):
                print('   ', k, '=', e[k])
