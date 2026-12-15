# -*- coding: utf-8 -*-
"""Add a small «الرئيسية» chip next to the logo in every preview page header."""
import io, os, re, glob

ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)

CSS = """
.bhome{display:inline-flex;align-items:center;height:30px;padding:0 12px;border-radius:999px;border:1px solid #DDE8D2;background:#F4F8EF;color:#1E4620;font-size:12px;font-weight:800;line-height:1;white-space:nowrap;flex:0 0 auto;text-decoration:none}
.bhome:hover{background:#E8710A;border-color:#E8710A;color:#fff}
@media (max-width:760px){.bhome{height:28px;padding:0 10px;font-size:11px}}
@media (max-width:600px){.bhome{height:26px;padding:0 9px;font-size:10.5px}}
"""

BRAND = re.compile(r'(<a class="brand" href="([^"]+)"[^\n]*?</a>)')
LINK = '\n  <a class="bhome" href="%s">الرئيسية</a>'


def add_markup(path):
    s = io.open(path, encoding='utf-8').read()
    if 'class="bhome"' in s:
        return 0
    m = BRAND.search(s)
    if not m:
        return -1
    s = s[:m.end(1)] + (LINK % m.group(2)) + s[m.end(1):]
    io.open(path, 'w', encoding='utf-8').write(s)
    return 1


def add_css(path, anchor=None, append=True):
    s = io.open(path, encoding='utf-8').read()
    if '.bhome{' in s:
        return 0
    if anchor and anchor in s:
        i = s.index(anchor)
        j = s.index('}', i) + 1
        s = s[:j] + CSS + s[j:]
    elif append:
        s = s.rstrip('\n') + '\n' + CSS
    else:
        return -1
    io.open(path, 'w', encoding='utf-8').write(s)
    return 1


files = sorted(glob.glob('preview/*.html')) + ['about-ref.html']
ok = miss = 0
for f in files:
    if '<header class="hd">' not in io.open(f, encoding='utf-8').read():
        continue
    r = add_markup(f)
    if r == 1:
        ok += 1
    elif r == -1:
        miss += 1
        print('NO BRAND:', f)

print('markup added:', ok, 'missing:', miss)

print('ref-shell.css css:', add_css('ref-shell.css'))
print('preview/index.html css:', add_css('preview/index.html', '.brand i{'))
