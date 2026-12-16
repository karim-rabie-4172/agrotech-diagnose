#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""زرار مشاركة واتساب على كل كارت أمراض في صفحات المحاصيل.

Idempotent: الكروت اللي فيها زرار بتتساب.
Usage: python3 _card_share.py [root]
"""
import io
import os
import re
import sys
import urllib.parse

BASE = 'https://karim-rabie-4172.github.io/agrotech-diagnose/'
OPEN = re.compile(r'<article class="am-card"(?P<attrs>[^>]*)>')
SKIP_DIRS = {'.git', '_site', 'node_modules', '_queue'}


def attrs_of(blob, key):
    m = re.search(key + r'="([^"]*)"', blob)
    return m.group(1) if m else ''


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else '.'
    touched = pages = 0
    for dirpath, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in sorted(files):
            if not name.endswith('.html'):
                continue
            if not (name.startswith('crop-') or name.startswith('amrad-crop-')):
                continue
            path = os.path.join(dirpath, name)
            with io.open(path, encoding='utf-8', errors='ignore') as fh:
                s = fh.read()
            if 'am-card' not in s:
                continue
            out = []
            pos = 0
            n = 0
            while True:
                m = OPEN.search(s, pos)
                if not m:
                    out.append(s[pos:])
                    break
                end = s.find('</article>', m.end())
                if end < 0:
                    out.append(s[pos:])
                    break
                end += len('</article>')
                block = s[m.start():end]
                out.append(s[pos:m.start()])
                if 'am-share' not in block:
                    cid = attrs_of(m.group('attrs'), 'id')
                    cname = attrs_of(m.group('attrs'), 'data-name')
                    cm = re.search(r'<span class="am-b"[^>]*>([^<]+)</span>', block)
                    crop = cm.group(1).strip() if cm else ''
                    link = BASE + name + ('#' + cid if cid else '')
                    wa = 'https://wa.me/?text=' + urllib.parse.quote(cname + ' — ' + crop + '\n' + link)
                    share = ('<p class="am-share-row"><a class="am-share" target="_blank" rel="noopener" '
                             'href="' + wa.replace('"', '&quot;') + '">مشاركة على واتساب</a></p>')
                    cut = block.rfind('</div>', 0, block.rfind('</article>'))
                    if cut < 0:
                        block = block.replace('</article>', share + '</article>')
                    else:
                        block = block[:cut] + share + block[cut:]
                    n += 1
                out.append(block)
                pos = end
            if n:
                with io.open(path, 'w', encoding='utf-8') as fh:
                    fh.write(''.join(out))
                touched += n
                pages += 1
    print('share added to %d card(s) on %d page(s)' % (touched, pages))


if __name__ == '__main__':
    main()
