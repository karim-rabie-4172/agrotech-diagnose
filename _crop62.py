import io, json, os
from PIL import Image

SRC = '/tmp/p62'
OUT = '/tmp/p62c'
CUT = {
    'apple-dust_mite-2': 0.07,
    'apple-dust_mite-3': 0.07,
    'pear-dust_mite-2': 0.07,
    'grape-الحجنه-2': 0.0,
    'grape-الحجنه-3': 0.13,
    'grape-الحجنه-4': 0.0,
}
items = json.load(io.open(SRC + '/mapping-batch62.json', encoding='utf-8'))['items']
os.makedirs(OUT + '/images', exist_ok=True)
new = []
for it in items:
    base = os.path.splitext(os.path.basename(it['file']))[0]
    pct = CUT.get(base, 0.0)
    im = Image.open(SRC + '/' + it['file'])
    w, h = im.size
    cut = int(round(h * pct))
    im2 = im.crop((0, 0, w, h - cut)) if cut else im
    name = base + '.jpg'
    im2.convert('RGB').save(OUT + '/images/' + name, 'JPEG', quality=92)
    print('%-24s %sx%s -> %sx%s (قطع %dpx)' % (base[:24], w, h, im2.size[0], im2.size[1], cut))
    new.append({'card_id': it['card_id'], 'file': 'images/' + name,
                'source_line_ar': it['source_line_ar'], 'width': im2.size[0], 'height': im2.size[1]})
json.dump({'items': new}, io.open(OUT + '/mapping-batch62c.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('items', len(new))
