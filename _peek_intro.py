# -*- coding: utf-8 -*-
"""يطبع نص مقدمة صفحة الأمراض + بلوك «اختار القسم» للمراجعة."""
import io, re

h = io.open('amrad.html', encoding='utf-8').read()
body = h[h.find('<body'):]
txt = re.sub(r'<[^>]+>', ' ', body)
txt = re.sub(r'\s+', ' ', txt)
print(txt[:800])
print('---- tiles ----')
m = re.search(r'اختار القسم.{0,1400}', txt)
print(m.group(0)[:1200] if m else 'none')
print('---- am-total in html ----')
for mm in re.finditer(r'id="am-total"[^>]*>([^<]*)<', h):
    print(repr(mm.group(1)))
