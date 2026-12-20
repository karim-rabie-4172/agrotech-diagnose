# -*- coding: utf-8 -*-
import glob, re
n_files = 0; n_imgs = 0
for f in sorted(glob.glob('*.html')):
    if f.startswith('_') or f.startswith('sample'):
        continue
    h = open(f, encoding='utf-8').read()
    if 'poster-' not in h:
        continue
    def strip(m):
        global n_imgs
        block = m.group(0)
        if 'poster-' not in block:
            return block
        new = re.sub(r'<a[^>]*>\s*<img[^>]*src="[^"]*poster-[^"]*"[^>]*>\s*</a>', '', block)
        new = re.sub(r'<img[^>]*src="[^"]*poster-[^"]*"[^>]*>', '', new)
        new = new.replace('دوس على البوستر يفتح بحجمه الكامل', 'تحميل البوستر بالحجم الكامل')
        if new != block:
            n_imgs += 1
        return new
    h2 = re.sub(r'<div class="bk"[^>]*>.*?</div>', strip, h, flags=re.S)
    if h2 != h:
        open(f, 'w', encoding='utf-8').write(h2)
        n_files += 1
print('files', n_files, 'blocks', n_imgs)
