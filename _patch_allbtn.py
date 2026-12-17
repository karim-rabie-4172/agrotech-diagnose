# -*- coding: utf-8 -*-
"""يضيف data-key لزرار «كل المحاصيل» في صفحة الأمراض (كان من غير مفتاح فبيفتح صفحة فاضية)."""
import io

P = 'amrad.html'
h = io.open(P, encoding='utf-8').read()
OLD = '<button class="am-crop" type="button" data-crop="كل المحاصيل" aria-pressed="false">'
NEW = '<button class="am-crop" data-key="x00" type="button" data-crop="كل المحاصيل" aria-pressed="false">'
if OLD in h:
    h = h.replace(OLD, NEW, 1)
    io.open(P, 'w', encoding='utf-8').write(h)
    print('data-key added to «كل المحاصيل»')
else:
    print('already patched' if 'data-key="x00"' in h else 'BUTTON NOT FOUND')
