#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""سطر كريدت صغير تحت صورة الهيرو للمحاصيل اللي صورها من ويكيميديا.

البيانات في data/hero-credits.json: {key: [نص الكريدت, لينك المصدر]}.
Idempotent: بيستبدل البلوك بين <!-- hero-credit:start --> و <!-- hero-credit:end -->.
"""
import io
import json
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
CR_PATH = os.path.join(ROOT, 'data', 'hero-credits.json')
START, END = '<!-- hero-credit:start -->', '<!-- hero-credit:end -->'
CSS = ('<style>.hero-credit{max-width:1180px;margin:0 auto;padding:6px 16px 0;font-size:11.5px;'
       'color:#6b7268;text-align:left}.hero-credit a{color:#2A5C2C;text-decoration:underline}</style>')


def main():
    if not os.path.exists(CR_PATH):
        print('no hero-credits.json')
        return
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
            a = s.index(START)
            b = s.index(END) + len(END)
            s = s[:a] + block + s[b:]
        elif '<!-- agro:start -->' in s:
            s = s.replace('<!-- agro:start -->', block + '\n<!-- agro:start -->', 1)
        else:
            print('no anchor in crop-%s.html' % key)
            continue
        io.open(path, 'w', encoding='utf-8').write(s)
        n += 1
    print('hero credits: %d page(s)' % n)


if __name__ == '__main__':
    main()
