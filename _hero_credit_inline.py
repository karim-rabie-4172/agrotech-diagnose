#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""سطر كريدت صغير تحت الهيرو (بعد إعادة بناء الصفحة).
البيانات في data/hero-credits.json: {key: [نص الكريدت, لينك المصدر]}.
Idempotent: بيستبدل البلوك بين <!-- hero-credit:start --> و <!-- hero-credit:end -->.
"""
import io, json, os
ROOT = os.path.dirname(os.path.abspath(__file__))
CR_PATH = os.path.join(ROOT, 'data', 'hero-credits.json')
START, END = '<!-- hero-credit:start -->', '<!-- hero-credit:end -->'
CSS = ('<style>.hero-credit{max-width:1180px;margin:0 auto;padding:8px 16px 0;font-size:11.5px;'
       'color:#6b7268;text-align:start}.hero-credit a{color:#2A5C2C;text-decoration:underline}</style>')


def main():
    credits = json.load(io.open(CR_PATH, encoding='utf-8'))
    n = 0
    for key, val in credits.items():
        text, url = val[0], val[1]
        path = os.path.join(ROOT, 'crop-%s.html' % key)
        if not os.path.exists(path):
            print('missing crop-%s.html' % key)
            continue
        s = io.open(path, encoding='utf-8').read()
        block = '%s%s<div class="hero-credit">%s — <a href="%s" target="_blank" rel="noopener">المصدر</a></div>%s' % (
            START, CSS, text, url, END)
        if START in s and END in s:
            a = s.index(START); b = s.index(END) + len(END)
            s = s[:a] + block + s[b:]
        else:
            anchor = '<div class="t-menu-wrap">'
            if anchor not in s:
                print('no anchor in crop-%s.html' % key); continue
            s = s.replace(anchor, block + '\n' + anchor, 1)
        io.open(path, 'w', encoding='utf-8').write(s)
        n += 1
    print('hero credits: %d page(s)' % n)


if __name__ == '__main__':
    main()
