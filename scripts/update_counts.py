#!/usr/bin/env python3
"""يعيد حساب أرقام الموقع من الملفات نفسها ويكتبها في صفحات HTML.
شغّله بعد أي إضافة/حذف بطاقات: python3 scripts/update_counts.py
- عدد البطاقات = مجموع بطاقات صفحات amrad-crop-*.html
- عدد المحاصيل = كروت دليل المحاصيل في crops.html
"""
import re, glob, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

AR = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')

def ar_num(n, sep=','):
    s = format(n, sep)
    out = s.translate(AR)
    return out.replace(',', '٬')

def main():
    cards = 0
    for f in glob.glob('amrad-crop-*.html'):
        cards += len(re.findall(r'class="am-body"', open(f, encoding='utf-8', errors='ignore').read()))
    crops = len(re.findall(r'<details class="ct-row cc"', open('crops.html', encoding='utf-8').read()))
    print(f'cards={cards} crops={crops}')

    forms_cards = {
        '2,278': format(cards, ','),            # latin digits
        '٢,٢٧٨': ar_num(cards, ','),            # arabic digits, arabic separator
        '٢٢٧٨':  str(cards).translate(AR),
    }
    old_crops, new_crops = '٨٣ محصول', '٨٨ محصول'
    changed = 0
    for f in glob.glob('*.html') + glob.glob('p4/*.html'):
        if os.path.basename(f).startswith('_'):
            continue
        t = open(f, encoding='utf-8', errors='ignore').read(); o = t
        for old, new in forms_cards.items():
            t = t.replace(old, new)
        t = t.replace(old_crops, new_crops).replace('83 محصول', '88 محصول')
        if t != o:
            open(f, 'w', encoding='utf-8').write(t); changed += 1
    print('files updated:', changed)

if __name__ == '__main__':
    main()
