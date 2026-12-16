# -*- coding: utf-8 -*-
"""عيّنتين للشكل الفاتح على صفحة محصول (الطماطم):

  preview-i.html — الحروف الكبيرة AGROTECH في الهيدر
  preview-j.html — نفس الصفحة من غير الحروف (هيدر عادي باللوجو)

الاتنين ساكنين للمراجعة بس. الموقع الحقيقي ما بيتلمسش.
"""
import io
import re
import shutil

import _apply_light_h as lh

SRC = 'crop-tomato.html'
MARK_RE = re.compile(r'\s*<svg class="lh-mark".*?</svg>', re.S)
TITLES = {
    'preview-i.html': 'الطماطم — عيّنة الشكل الفاتح (بالحروف)',
    'preview-j.html': 'الطماطم — عيّنة الشكل الفاتح (من غير الحروف)',
}


def build(out, letters):
    shutil.copyfile(SRC, out)
    lh.process_html(out)
    s = io.open(out, encoding='utf-8').read()
    s = re.sub(r'<script[^>]*js/splash\.js[^>]*></script>\s*', '', s)
    if not letters:
        s = MARK_RE.sub('', s, count=1)
        s = s.replace('<div class="lh-hero">', '<div class="lh-hero lh-hero--plain">', 1)
    if 'name="robots"' not in s:
        s = s.replace('<title>', '<meta name="robots" content="noindex">\n<title>', 1)
    s = re.sub(r'<title>.*?</title>', '<title>%s | اجرو تيك جروب</title>' % TITLES[out],
               s, count=1, flags=re.S)
    io.open(out, 'w', encoding='utf-8').write(s)
    print('wrote', out, len(s), 'letters:', letters)


build('preview-i.html', True)
build('preview-j.html', False)
