from PIL import Image
import numpy as np, base64, os

SRC = '/downloads/image-4c7e44c8.jpg'
REPO = '/downloads/agrotech-repo/'
CREAM = (247, 244, 236, 255)

im = Image.open(SRC).convert('RGB')
a = np.asarray(im).astype(np.float32)

# --- white -> alpha (un-premultiply) ---
lum = a.min(axis=2)
alpha = np.clip(255.0 - lum, 0, 255)
al = np.where(alpha > 0, alpha / 255.0, 1.0)
rgb = (a - (1.0 - al)[..., None] * 255.0) / al[..., None]
rgb = np.clip(rgb, 0, 255)
out = np.dstack([rgb, alpha]).astype(np.uint8)
rgba = Image.fromarray(out, 'RGBA')

# --- trim ---
bbox = rgba.split()[3].point(lambda v: 255 if v > 8 else 0).getbbox()
print('bbox', bbox)
logo = rgba.crop(bbox)
W, H = logo.size
print('trimmed', W, H)

# emblem ends where the wordmark starts (gap ~485 in source rows)
emblem_h = int(round(H * (485 - bbox[1]) / (bbox[3] - bbox[1])))
emblem = logo.crop((0, 0, W, emblem_h))
# lockup without the tagline
lockup_h = int(round(H * (619 - bbox[1]) / (bbox[3] - bbox[1])))
lockup = logo.crop((0, 0, W, lockup_h))

def save(img, path, height=None):
    if height:
        w = int(round(img.width * height / img.height))
        img = img.resize((w, height), Image.LANCZOS)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.save(path, optimize=True)
    print(path, img.size, round(os.path.getsize(path) / 1024, 1), 'KB')

# header lockup (2x for retina)
save(lockup, REPO + 'icons/brand/logo-agrotech.png', height=280)
save(emblem, REPO + 'icons/brand/logo-emblem-new.png', height=320)

def on_bg(img, size, bg, pad_ratio):
    canvas = Image.new('RGBA', (size, size), bg)
    inner = int(size * (1 - 2 * pad_ratio))
    w = inner
    h = int(round(img.height * w / img.width))
    if h > inner:
        h = inner
        w = int(round(img.width * h / img.height))
    r = img.resize((w, h), Image.LANCZOS)
    canvas.alpha_composite(r, ((size - w) // 2, (size - h) // 2))
    return canvas.convert('RGB')

emblem_trim = emblem.crop(emblem.split()[3].point(lambda v: 255 if v > 8 else 0).getbbox())

# app icons: emblem on cream, comfortable padding
save(on_bg(emblem_trim, 192, CREAM, 0.13).convert('RGB'), REPO + 'icons/agrotech-192.png')
save(on_bg(emblem_trim, 512, CREAM, 0.13).convert('RGB'), REPO + 'icons/agrotech-512.png')
save(on_bg(emblem_trim, 512, CREAM, 0.24).convert('RGB'), REPO + 'icons/agrotech-maskable-512.png')
save(on_bg(emblem_trim, 180, (255, 255, 255, 255), 0.10).convert('RGB'), REPO + 'icons/agrotech-180.png')
save(on_bg(emblem_trim, 32, CREAM, 0.04).convert('RGB'), REPO + 'icons/agrotech-32.png')

# favicon.ico multi-size
ico_src = on_bg(emblem_trim, 256, CREAM, 0.06).convert('RGB')
ico_src.save(REPO + 'favicon.ico', sizes=[(16, 16), (32, 32), (48, 48)])
print('favicon.ico', round(os.path.getsize(REPO + 'favicon.ico') / 1024, 1), 'KB')

# svg icon: embed the 180 png
with open(REPO + 'icons/agrotech-180.png', 'rb') as f:
    b64 = base64.b64encode(f.read()).decode()
svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 180 180" width="180" height="180">'
       '<rect width="180" height="180" fill="#f7f4ec"/>'
       '<image width="180" height="180" href="data:image/png;base64,%s"/></svg>') % b64
open(REPO + 'icons/agrotech-icon.svg', 'w', encoding='utf-8').write(svg)
print('svg', round(os.path.getsize(REPO + 'icons/agrotech-icon.svg') / 1024, 1), 'KB')
