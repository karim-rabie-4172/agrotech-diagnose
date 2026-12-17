import json
P = '/downloads/hv2/data/crop-content.json'
cc = json.load(open(P, encoding='utf-8'))
e = next(x for x in cc['tomato']['entries'] if x['id'] == 'اعفان-الجذور-وموت-البادرات')
new = 'images/disease-crops/tomato-اعفان-الجذور-وموت-البادرات.jpg'
old = e.get('img')
e['img'] = new
e['img_source'] = e.pop('img2_source', e.get('img_source', ''))
e.pop('img2_page', None)
e['img2'] = old
print('img  ->', e['img'])
print('img2 ->', e['img2'])
json.dump(cc, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
