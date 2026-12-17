# -*- coding: utf-8 -*-
"""يشيل زرار «محاصيل الحبوب» من قايمة المحاصيل في صفحة الأمراض."""
import io
import re

P = 'amrad.html'
h = io.open(P, encoding='utf-8').read()
m = re.search(r'<button class="am-crop"[^>]*data-crop="محاصيل الحبوب"[^>]*>.*?</button>', h, re.S)
if m:
    print('removing:', m.group(0)[:160])
    h = h.replace(m.group(0), '', 1)
    io.open(P, 'w', encoding='utf-8').write(h)
    print('removed. still present?', 'محاصيل الحبوب' in h)
else:
    print('button not found; present in file?', 'محاصيل الحبوب' in h)
