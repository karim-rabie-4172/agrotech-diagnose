# -*- coding: utf-8 -*-
"""يحسّن قص الصور العريضة: يختار المربع اللي فيه أعلى تفاصيل (بدل النص الأعمى)."""
import io

P = '_add_bulletin_cards.py'
s = io.open(P, encoding='utf-8').read()

old = """        if h and w / float(h) > 2.2:      # شريط عريض: اقص مربع من النص
            side = h
            left = max(0, (w - side) // 2)
            im = im.crop((left, 0, left + side, side))
            w, h = im.size"""

new = """        if h and w / float(h) > 2.2:      # شريط عريض: اقص المربع الأكثر تفاصيل
            from PIL import ImageStat, ImageFilter
            side = h
            best, best_score = 0, -1.0
            step = max(1, (w - side) // 24)
            for left in range(0, w - side + 1, step):
                patch = im.crop((left, 0, left + side, side)).convert('L')
                score = ImageStat.Stat(patch.filter(ImageFilter.FIND_EDGES)).stddev[0]
                if score > best_score:
                    best_score, best = score, left
            im = im.crop((best, 0, best + side, side))
            w, h = im.size"""

assert old in s
s = s.replace(old, new, 1)
io.open(P, 'w', encoding='utf-8').write(s)
print('smart wide-crop patched')
