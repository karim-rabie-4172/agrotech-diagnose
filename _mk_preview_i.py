# -*- coding: utf-8 -*-
"""عيّنة الشكل الفاتح على صفحة محصول (الطماطم) → preview-i.html.

بياخد crop-tomato.html زي ما هو، يطبّق عليه الثيم الفاتح الموحّد، ويطلع نسخة
ساكنة للمراجعة بس. الموقع الحقيقي ما بيتلمسش.
"""
import io
import re
import shutil
import _apply_light_h as lh

SRC = 'crop-tomato.html'
OUT = 'preview-i.html'

shutil.copyfile(SRC, OUT)
lh.process_html(OUT)

s = io.open(OUT, encoding='utf-8').read()
s = re.sub(r'<script[^>]*js/splash\.js[^>]*></script>\s*', '', s)
if 'name="robots"' not in s:
    s = s.replace('<title>', '<meta name="robots" content="noindex">\n<title>', 1)
s = re.sub(r'<title>.*?</title>',
           '<title>الطماطم — عيّنة الشكل الفاتح | اجرو تيك جروب</title>', s, count=1, flags=re.S)
io.open(OUT, 'w', encoding='utf-8').write(s)
print('wrote', OUT, len(s))
