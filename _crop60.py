import io, json, os
from PIL import Image

SRC = '/tmp/p60'
OUT = '/tmp/p60c'
CROP_PCT = 0.05
items = json.load(io.open(SRC + '/mapping-batch60.json', encoding='utf-8'))['items']
skip = {'wheat-دوده-في-القمح-2'}  # الكولاج: مرفوض
os.makedirs(OUT + '/images', exist_ok=True)
new = []
for it in items:
    base = os.path.splitext(os.path.basename(it['file']))[0]
    if base in skip:
        print('SKIP', base)
        continue
    im = Image.open(SRC + '/' + it['file'])
    w, h = im.size
    cut = int(round(h * CROP_PCT))
    im2 = im.crop((0, 0, w, h - cut))
    name = base + '.jpg'
    im2.convert('RGB').save(OUT + '/images/' + name, 'JPEG', quality=92)
    print('%-58s %sx%s -> %sx%s (قطع %dpx)' % (base[:56], w, h, im2.size[0], im2.size[1], cut))
    new.append({'card_id': it['card_id'], 'file': 'images/' + name,
                'source_line_ar': it['source_line_ar'], 'width': im2.size[0], 'height': im2.size[1]})
json.dump({'items': new}, io.open(OUT + '/mapping-batch60c.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('items', len(new))
