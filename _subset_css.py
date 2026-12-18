# -*- coding: utf-8 -*-
"""Subset preview3 CSS to the selectors the 40 pages actually use, then report weights."""
import os, re, glob

BASE = '/downloads/hv2/preview3'
css_path = BASE + '/assets/site.css'
css = open(css_path, encoding='utf-8').read()
orig = len(css.encode())

used = set()
for f in glob.glob(BASE + '/*.html'):
    t = open(f, encoding='utf-8').read()
    for m in re.finditer(r'class="([^"]+)"', t):
        for c in m.group(1).split():
            used.add(c)
print('used classes:', len(used))

# tokenise CSS into top-level blocks
def split_blocks(text):
    out, depth, buf = [], 0, ''
    for ch in text:
        buf += ch
        if ch == '{':
            depth += 1
        elif ch == '}':
            depth -= 1
            if depth == 0:
                out.append(buf)
                buf = ''
    if buf.strip():
        out.append(buf)
    return out

blocks = split_blocks(css)
kept, dropped = [], 0
for b in blocks:
    head = b.split('{', 1)[0].strip()
    if head.startswith('@media') or head.startswith('@supports'):
        inner = b[b.find('{') + 1:b.rfind('}')]
        sub = split_blocks(inner)
        keep_sub = []
        for sb in sub:
            h2 = sb.split('{', 1)[0]
            cls = set(re.findall(r'\.([A-Za-z0-9_-]+)', h2))
            if not cls or (cls & used):
                keep_sub.append(sb)
            else:
                dropped += 1
        if keep_sub:
            kept.append(head + '{' + ''.join(keep_sub) + '}')
        continue
    if head.startswith('@font-face') or head.startswith('@keyframes') or head.startswith('@-webkit-keyframes'):
        kept.append(b)
        continue
    cls = set(re.findall(r'\.([A-Za-z0-9_-]+)', head))
    if not cls or (cls & used):
        kept.append(b)
    else:
        dropped += 1

new_css = ''.join(kept)
open(css_path, 'w', encoding='utf-8').write(new_css)
print('css %.0f KB -> %.0f KB (dropped %d rules)' % (orig / 1024, len(new_css.encode()) / 1024, dropped))

# weights for tomato page
page = BASE + '/tomato.html'
t = open(page, encoding='utf-8').read()
srcs = re.findall(r'src="(images/opt/[^"]+)"', t)
first = srcs[:24]
sz = lambda lst: sum(os.path.getsize(os.path.join(BASE, s)) for s in lst if os.path.exists(os.path.join(BASE, s)))
css_kb = len(new_css.encode()) / 1024
html_kb = len(t.encode()) / 1024
print('tomato: HTML %.0f KB + CSS %.0f KB' % (html_kb, css_kb))
print('first view: %.0f KB' % (html_kb + css_kb + sz(first) / 1024))
print('full page:  %.0f KB' % (html_kb + css_kb + sz(srcs) / 1024))
