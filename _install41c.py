import glob, json, os, re, unicodedata
from PIL import Image

ROOT = '/downloads/hv2'
PKG = '/tmp/p41'
items = json.load(open(glob.glob(PKG + '/**/mapping*.json', recursive=True)[0], encoding='utf-8'))
items = items['items'] if isinstance(items, dict) else items


def norm(s):
    s = unicodedata.normalize('NFKD', s or '')
    s = re.sub(r'[\u064B-\u0652\u0640]', '', s)
    for a, b in (('أ', 'ا'), ('إ', 'ا'), ('آ', 'ا'), ('ى', 'ي'), ('ة', 'ه')):
        s = s.replace(a, b)
    s = re.sub(r'[^\w\u0600-\u06FF ]', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()


it = next(x for x in items if x['crop'] == 'dill')
p = ROOT + '/data/amrad/dill.json'
cards = json.load(open(p, encoding='utf-8'))
n = norm(it['name_ar'])
cands = [c for c in cards if norm(c['name'])[:14] == n[:14] or n[:10] in norm(c['name'])]
print('candidates:', [c['name'] for c in cands])
c = cands[0]
src = PKG + '/' + it['file']
dst = 'images/amrad/%s.webp' % os.path.splitext(os.path.basename(src))[0]
with Image.open(src) as im:
    print('size', im.size)
    im.convert('RGB').save(ROOT + '/' + dst, 'WEBP', quality=84, method=6)
c.setdefault('images', []).append(dst)
c.setdefault('img_srcs', []).append(it['source_line_ar'].strip())
c.setdefault('img_licenses', []).append(it.get('license', ''))
json.dump(cards, open(p, 'w', encoding='utf-8'), ensure_ascii=False)
print('OK dill', c['name'], '->', dst, len(c['images']), 'imgs')
