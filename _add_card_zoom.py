# -*- coding: utf-8 -*-
"""يفعّل الـlightbox (js/img-zoom.js) على كروت الأمراض:
- amrad.html: بيشيل الهاندلر القديم بتاع #fg-zoom (عشان مايفتحش أوفرلاي تاني) وبيضيف img-zoom.js
- amrad-crop-*.html: بيضيف img-zoom.js (مكانش فيها lightbox خالص)
- disease-*.html: بيفك لينك الصورة (كان بيفتح تاب جديد) عشان الضغط يكبّر بس
التشغيل: python3 _add_card_zoom.py
"""
import glob
import io
import re

TAG = '<script src="js/img-zoom.js?v=1" defer></script>'
OLD_HANDLER = re.compile(
    r"\n?\s*var z=document\.getElementById\('fg-zoom'\), zi=z\.querySelector\('img'\);.*?document\.addEventListener\('keydown', function\(e\)\{ if\(e\.key==='Escape'\) close\(\); \}\);",
    re.S)


def ensure_tag(s):
    if 'js/img-zoom.js' in s:
        return s
    if '</body>' in s:
        return s.replace('</body>', TAG + '\n</body>', 1)
    if '</html>' in s:
        return s.replace('</html>', TAG + '\n</html>', 1)
    return s + '\n' + TAG + '\n'


def strip_anchor(s):
    pat = re.compile(
        r'<a href="(images/amrad/[^"]+)" target="_blank" rel="noopener" style="([^"]*)">(<img [^>]*>)</a>')
    return pat.sub(lambda m: '<span style="%s;display:block">%s</span>' % (m.group(2), m.group(3)), s)


def main():
    changed = []
    p = 'amrad.html'
    s = io.open(p, encoding='utf-8').read()
    b = s
    s = OLD_HANDLER.sub('', s, count=1)
    s = ensure_tag(s)
    if s != b:
        io.open(p, 'w', encoding='utf-8').write(s)
        changed.append(p)
    for p in sorted(glob.glob('amrad-crop-*.html')):
        s = io.open(p, encoding='utf-8').read()
        b = s
        s = ensure_tag(s)
        if s != b:
            io.open(p, 'w', encoding='utf-8').write(s)
            changed.append(p)
    for p in sorted(glob.glob('disease-*.html')):
        s = io.open(p, encoding='utf-8').read()
        b = s
        s = strip_anchor(ensure_tag(s))
        if s != b:
            io.open(p, 'w', encoding='utf-8').write(s)
            changed.append(p)
    print('pages changed:', len(changed))


if __name__ == '__main__':
    main()
