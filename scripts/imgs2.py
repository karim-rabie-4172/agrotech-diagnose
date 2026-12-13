# -*- coding: utf-8 -*-
import os, sys, re
import fitz
from PIL import Image, ImageChops

OUT = '/downloads/cut/imgs/'
os.makedirs(OUT, exist_ok=True)

def trim(im, pad=8):
    bg = Image.new('RGB', im.size, (255, 255, 255))
    diff = ImageChops.difference(im.convert('RGB'), bg)
    bbox = diff.point(lambda p: 255 if p > 12 else 0).getbbox()
    if not bbox: return im
    l, t, r, b = bbox
    return im.crop((max(0,l-pad), max(0,t-pad), min(im.width,r+pad), min(im.height,b+pad)))

def render_book(src, entries, tag, dpi=200, min_w=1200, footer=True):
    doc = fitz.open(src)
    made = []
    for name, crop, page in entries:
        p = doc[page-1]
        zoom = dpi/72.0
        pm = p.get_pixmap(matrix=fitz.Matrix(zoom, zoom), alpha=False)
        im = Image.frombytes('RGB', (pm.width, pm.height), pm.samples)
        if footer:
            blocks = p.get_text('blocks')
            cut = None
            for b in blocks:
                if re.match(r'^(Page\s*\d+|\d+\s*$|©)', b[4].strip()) and b[1] > p.rect.height*0.85:
                    cut = b[1] if cut is None else min(cut, b[1])
            if cut:
                h = int((cut-6)*zoom)
                if 0 < h < im.height: im = im.crop((0,0,im.width,h))
        im = trim(im)
        if im.width < min_w:
            f = min_w/im.width
            im = im.resize((int(im.width*f), int(im.height*f)), Image.LANCZOS)
        fn = '%s-%s-%s-ص%d.jpg' % (name, crop, tag, page)
        path = OUT + fn
        im.save(path, 'JPEG', quality=88, optimize=True)
        made.append((fn, path, im.size, os.path.getsize(path)))
    return made

RICE = ('/downloads/books2/rice-icarcrri.pdf', [
  ('اللفحة-بلاست','الأرز',6),('التبقع-البني','الأرز',7),('لفحة-الغمد','الأرز',8),
  ('عفن-الغمد','الأرز',9),('التفحم-الكاذب','الأرز',10),('البكانا-عفن-القدم','الأرز',11),
  ('لفحة-البادرات','الأرز',12),('اللفحة-البكتيرية','الأرز',13),('التخطيط-البكتيري','الأرز',14),
  ('عفن-الغمد-البكتيري','الأرز',15),('تنجرو-الأرز','الأرز',16),
], 'rice-icar-crri')

if __name__ == '__main__':
    src, entries, tag = RICE
    res = render_book(src, entries, tag, footer=False)
    print('%s: %d images, %.1f MB' % (tag, len(res), sum(r[3] for r in res)/1048576.0))
    for fn, path, size, sz in res[:2]:
        print('  ', fn, size, round(sz/1024), 'KB')
