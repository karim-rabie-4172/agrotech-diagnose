# -*- coding: utf-8 -*-
"""Move the quick links into a thin row under the logo: الرئيسية / المكتبة / المعرض / من نحن."""
import io, os, glob, re

ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)

OLD = re.compile(r"\n\.bnav\{[^}]*\}\n\.bnav a\{[^}]*\}\n\.bnav a:hover\{[^}]*\}\n\.bnav a\.on\{[^}]*\}\n@media \(max-width:760px\)\{\.bnav[^\n]*\n@media \(max-width:600px\)\{\.bnav[^\n]*\n")

NEW = """
/* thin quick-links row under the logo */
.row-q{flex-wrap:wrap}
.subnav{order:9;flex:1 0 100%;display:flex;align-items:center;gap:20px;padding:0;margin-top:2px;border-top:1px solid #EEF3E7;overflow-x:auto;white-space:nowrap;scrollbar-width:none;-webkit-overflow-scrolling:touch}
.subnav::-webkit-scrollbar{display:none}
.subnav a{flex:0 0 auto;font-size:12.5px;font-weight:800;color:#1E4620;text-decoration:none;padding:7px 0 6px;border-bottom:2px solid transparent}
.subnav a:hover{color:#E8710A}
.subnav a.on{color:#E8710A;border-bottom-color:#E8710A}
@media (max-width:760px){.subnav{gap:16px}.subnav a{font-size:12px;padding:6px 0 5px}}
@media (max-width:600px){.subnav{order:5;gap:15px}.subnav a{font-size:11.5px;padding:6px 0 5px}.hsearch{order:6}}
"""

NAV = re.compile(r'[ \t]*<nav class="bnav"[^>]*>.*?</nav>\n')


def css_fix(path, at_end=True):
    s = io.open(path, encoding='utf-8').read()
    if '.subnav{' in s:
        return 'already'
    n = OLD.sub('\n', s)
    if n == s:
        n = '\n'.join(l for l in s.split('\n') if '.bnav' not in l)
    if at_end:
        i = n.rindex('</style>')
        n = n[:i] + NEW + n[i:]
    else:
        n = n.rstrip('\n') + '\n' + NEW
    io.open(path, 'w', encoding='utf-8').write(n)
    return 'ok'


def nav_html(prefix, current):
    items = [('index.html', 'الرئيسية'), ('library.html', 'المكتبة'),
             ('gallery.html', 'المعرض'), ('about.html', 'من نحن')]
    parts = []
    for href, label in items:
        cls = ' class="on"' if href == current else ''
        parts.append('<a%s href="%s%s">%s</a>' % (cls, prefix, href, label))
    return '<nav class="subnav" aria-label="روابط سريعة">' + ''.join(parts) + '</nav>'


def patch(path, prefix, current):
    s = io.open(path, encoding='utf-8').read()
    if '<header class="hd">' not in s:
        return 'skip'
    if 'class="subnav"' in s:
        return 'already'
    if not NAV.search(s):
        return 'no-nav'
    s = NAV.sub('', s, count=1)
    # the header's own row gets the wrap class
    i = s.index('<header class="hd">')
    j = s.index('<div class="row">', i)
    s = s[:j] + '<div class="row row-q">' + s[j + len('<div class="row">'):]
    # insert the thin row as the last child of .row
    k = s.index('</div></div></header>', i)
    s = s[:k] + '  ' + nav_html(prefix, current) + '\n' + s[k:]
    io.open(path, 'w', encoding='utf-8').write(s)
    return 'ok'


from collections import Counter
res = Counter()
for f in sorted(glob.glob('preview/*.html')):
    name = os.path.basename(f)
    cur = name if name in ('index.html', 'about.html', 'gallery.html') else ''
    res[patch(f, '', cur)] += 1
print('pages:', dict(res))
print('about-ref:', patch('about-ref.html', '', ''))
print('css ref-shell:', css_fix('ref-shell.css', at_end=False))
print('css preview/index:', css_fix('preview/index.html', at_end=True))
