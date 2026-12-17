import json
cc = json.load(open('/downloads/hv2/data/crop-content.json', encoding='utf-8'))
for e in cc['pepper']['entries']:
    vals = [e.get(k) or '' for k in ['img'] + ['img%d' % i for i in range(2, 9)]]
    s = ' '.join(vals)
    if 'phytophthora' in s.lower() or 'فيوفثثورا' in s or 'فيتوفثورا' in s:
        print(e['id'], '|', e.get('name_ar'), '|', [v for v in vals if v])
print('--- total pepper entries:', len(cc['pepper']['entries']))
