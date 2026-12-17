import json, os, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = '/downloads/hv2'
cc = json.load(open(ROOT + '/data/crop-content.json', encoding='utf-8'))
keys = [k for k in cc if k != 'version']
done = set(sys.argv[1].split(',')) if len(sys.argv) > 1 and sys.argv[1] else set()
rest = [k for k in keys if k not in done and os.path.exists(ROOT + '/images/heroes/%s.jpg' % k)]
print('rest', len(rest))
try:
    font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 26)
except Exception:
    font = ImageFont.load_default()
CELL = 320
COLS = 5
PER = COLS * 3
for s in range(0, len(rest), PER):
    chunk = rest[s:s + PER]
    rows = (len(chunk) + COLS - 1) // COLS
    sh = Image.new('RGB', (CELL * COLS, CELL * rows), 'white')
    d = ImageDraw.Draw(sh)
    for j, k in enumerate(chunk):
        im = Image.open(ROOT + '/images/heroes/%s.jpg' % k).convert('RGB')
        im.thumbnail((CELL - 6, CELL - 6))
        x = (j % COLS) * CELL
        y = (j // COLS) * CELL
        sh.paste(im, (x + 3, y + 3))
        d.rectangle([x, y, x + CELL - 1, y + CELL - 1], outline='black')
        d.rectangle([x + 3, y + 3, x + 190, y + 33], fill='yellow')
        d.text((x + 7, y + 4), k, fill='black', font=font)
    out = '/downloads/heroes-all-%d.png' % (s // PER + 1)
    sh.save(out)
    print(out, chunk)
