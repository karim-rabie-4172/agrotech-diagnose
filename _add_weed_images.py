import os, shutil
from PIL import Image

os.makedirs('images/weeds', exist_ok=True)
added, replaced = [], []
for f in sorted(os.listdir('/tmp/gimg')):
    src = os.path.join('/tmp/gimg', f)
    dst = os.path.join('images/weeds', f)
    if os.path.exists(dst):
        try:
            w1 = Image.open(dst).size[0]
            w2 = Image.open(src).size[0]
        except Exception:
            w1 = w2 = 0
        if w2 > w1:
            shutil.copy2(src, dst)
            replaced.append((f, w1, w2))
    else:
        shutil.copy2(src, dst)
        added.append(f)
print('added:', len(added), added)
print('replaced (bigger):', len(replaced), replaced)
