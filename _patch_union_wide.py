# -*- coding: utf-8 -*-
"""ترقيات لأداة إضافة دفعات النشرات:
1) --union : دمج صور الكارت الجديدة مع الموجودة بدل استبدالها.
2) الصور العريضة (نسبة > 2.2) تتقص مربع من النص قبل العرض.
"""
import io

P = '_add_bulletin_cards.py'
s = io.open(P, encoding='utf-8').read()

# 1) قص الصور العريضة لمربع
old_conv = """        im = Image.open(f).convert('RGB')
        w, h = im.size
        scale = 2 if max(w, h) < 700 else 1"""
new_conv = """        im = Image.open(f).convert('RGB')
        w, h = im.size
        if h and w / float(h) > 2.2:      # شريط عريض: اقص مربع من النص
            side = h
            left = max(0, (w - side) // 2)
            im = im.crop((left, 0, left + side, side))
            w, h = im.size
        scale = 2 if max(w, h) < 700 else 1"""
assert old_conv in s
s = s.replace(old_conv, new_conv, 1)

# 2) فلاج --union
s = s.replace("""    force_images = '--force-images' in sys.argv""",
              """    force_images = '--force-images' in sys.argv
    union_images = '--union' in sys.argv""")

old_merge = """                if (not e.get('images') and hit.get('images')) and not force_images:"""
new_merge = """                if union_images and hit.get('images') and e.get('images'):
                    union = list(e['images'])
                    srcs = list(e.get('img_srcs') or [])
                    lics = list(e.get('img_licenses') or [])
                    old_srcs = hit.get('img_srcs') or []
                    old_lics = hit.get('img_licenses') or []
                    for i, im in enumerate(hit['images']):
                        if im not in union:
                            union.append(im)
                            srcs.append(old_srcs[i] if i < len(old_srcs) else (hit.get('img_src') or ''))
                            lics.append(old_lics[i] if i < len(old_lics) else '')
                    merged['images'] = union
                    merged['img_srcs'] = srcs
                    merged['img_licenses'] = lics
                if (not e.get('images') and hit.get('images')) and not force_images:"""
assert old_merge in s
s = s.replace(old_merge, new_merge, 1)

io.open(P, 'w', encoding='utf-8').write(s)
print('patched: union + wide-crop')
