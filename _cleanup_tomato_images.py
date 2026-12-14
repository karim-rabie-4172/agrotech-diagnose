# -*- coding: utf-8 -*-
"""مراجعة بصرية لصور كروت الطماطم: شيل المكرر واللي عليه نص/رقم/ختم والمش واضح."""
import io, json, os, glob

ROOT = os.path.dirname(os.path.abspath(__file__))
REJECT = {
    # ختم/نص/رقم مطبوع
    'images/amrad/amrad-g1-tomato01.webp': 'ختم ©T.A. Zitter',
    'images/amrad/amrad-g1-tomato04.webp': 'نفس صورة tomato01 وعليها ختم ©T.A. Zitter',
    'images/amrad/amrad-tomato-tomato-dampingoff-1.webp': 'نفس الصورة وعليها ختم ©T.A. Zitter',
    'images/amrad/amrad-ref-tomato-n2.webp': 'ختم ©T.A. Zitter',
    'images/amrad/amrad-ref-tomato-n3.webp': 'رقم مطبوع 156804',
    'images/amrad/amrad-g1-tomato06.webp': 'نص حقوق مطبوع على الصورة',
    'images/amrad/amrad-g1-tomato10.webp': 'نص حقوق مطبوع (D. Blancard)',
    'images/amrad/amrad-g1-tomato11.webp': 'نص حقوق مطبوع (D. Blancard)',
    # مكرر
    'images/amrad/amrad-g1-amrad-tomato-17-tomato-pith-necrosis.webp': 'نفس صورة 07 على نفس الكارت',
    'images/amrad/amrad-ref-tomato-n1.webp': 'نفس صورة 24-1',
    'images/amrad/amrad-ref-tomato-n4.webp': 'نفس صورة 26-2',
    'images/amrad/amrad-ref-tomato-n5.webp': 'نفس صورة 26-1',
    'images/amrad/amrad-ref-tomato-n7.webp': 'نفس صورة 31-1',
    'images/amrad/amrad-ref-tomato-n9.webp': 'نفس صورة 20-2',
    'images/amrad/amrad-ref-tomato-n10.webp': 'نفس صورة 30-1',
    'images/amrad/amrad-ref-tomato-n11.webp': 'نفس صورة 23-1',
    'images/amrad/amrad-ref-tomato-n12.webp': 'نفس صورة 22-2',
    'images/amrad/amrad-ref-tomato-n13.webp': 'نفس صورة 25-1',
    'images/amrad/amrad-ref-tomato-n14.webp': 'نفس صورة 21-1',
    'images/amrad/amrad-ref-tomato-n15.webp': 'نفس صورة 32-1',
    'images/amrad/amrad-ref-tomato-n17.webp': 'نفس صورة 33-1',
    'images/amrad/amrad-ref-tomato-n18.webp': 'نفس صورة 28-1',
    # مش أعراض / ستوديو
    'images/amrad/amrad-g1-tomato05.webp': 'ستوديو خلفية سودا وصورة 244 بكسل',
    'images/amrad/amrad-ref-tomato-17-3.webp': 'صورة جذور مش أعراض موزايك',
}

d = json.load(io.open(os.path.join(ROOT, 'data', 'amrad.json'), encoding='utf-8'))
removed = []
for sec in d['sections']:
    for c in sec['cards']:
        ims = c.get('images') or []
        keep = []
        for im in ims:
            if im in REJECT:
                removed.append((c['crop'], c['name'], im, REJECT[im]))
            else:
                keep.append(im)
        if keep != ims:
            c['images'] = keep
            if not keep:
                c['img_src'] = ''
json.dump(d, io.open(os.path.join(ROOT, 'data', 'amrad.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# امسح الملفات لو مش مستخدمة في أي مكان تاني
allrefs = ''
for f in glob.glob(os.path.join(ROOT, 'data', '*.json')):
    allrefs += io.open(f, encoding='utf-8').read()
for f in glob.glob(os.path.join(ROOT, '*.html')):
    allrefs += io.open(f, encoding='utf-8', errors='ignore').read()
deleted = 0
for crop, name, im, why in removed:
    p = os.path.join(ROOT, im)
    base = os.path.basename(im)
    if allrefs.count(base) == 0 and os.path.exists(p):
        os.remove(p); deleted += 1
print('removed refs:', len(removed), 'files deleted:', deleted)
for r in removed:
    print(' -', r[0], '|', r[1], '|', os.path.basename(r[2]), '|', r[3])
