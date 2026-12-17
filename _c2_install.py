import glob, json, os
from PIL import Image

ROOT = '/downloads/hv2'
src = glob.glob('/tmp/c2/**/citrus-green-mould-wikimedia.jpg', recursive=True)[0]
dst = 'images/amrad/citrus-green-mould-wikimedia.webp'
with Image.open(src) as im:
    print('size', im.size)
    im.convert('RGB').save(ROOT + '/' + dst, 'WEBP', quality=84, method=6)
p = ROOT + '/data/amrad/citrus.json'
cards = json.load(open(p, encoding='utf-8'))
c = next(x for x in cards if x['name'] == 'العفن الأخضر والأزرق في ثمار الموالح')
c.setdefault('images', []).append(dst)
c.setdefault('img_srcs', []).append(
    'المصدر: ويكيميديا كومنز — تصوير Alison Northup — رخصة CC BY 4.0 — '
    'https://commons.wikimedia.org/wiki/File:Penicillium_digitatum_28643145.jpg')
c.setdefault('img_licenses', []).append('CC BY 4.0')
c['img_src'] = c['img_srcs'][0]
json.dump(cards, open(p, 'w', encoding='utf-8'), ensure_ascii=False)
print('OK', c['name'], '->', dst, len(c['images']), 'imgs')
