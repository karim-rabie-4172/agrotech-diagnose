from PIL import Image, ImageDraw, ImageFont
import sys
keys = sys.argv[2:]
out = sys.argv[1]
try:
    font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 32)
except Exception:
    font = ImageFont.load_default()
CELL = 380
COLS = 3
ROWS = (len(keys) + COLS - 1) // COLS
sh = Image.new('RGB', (CELL * COLS, CELL * ROWS), 'white')
d = ImageDraw.Draw(sh)
for j, k in enumerate(keys):
    im = Image.open('/downloads/hv2/images/heroes/%s.jpg' % k).convert('RGB')
    im.thumbnail((CELL - 8, CELL - 8))
    x = (j % COLS) * CELL
    y = (j // COLS) * CELL
    sh.paste(im, (x + 4, y + 4))
    d.rectangle([x, y, x + CELL - 1, y + CELL - 1], outline='black')
    d.rectangle([x + 4, y + 4, x + 220, y + 42], fill='yellow')
    d.text((x + 10, y + 5), k, fill='black', font=font)
sh.save(out)
print('ok', out, sh.size)
