# -*- coding: utf-8 -*-
"""Header quick links next to the logo: الرئيسية / المكتبة / المعرض / من نحن."""
import io, os, glob, re

ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)

OLD_CSS = re.compile(r"\n\.bhome\{[^}]*\}\n\.bhome:hover\{[^}]*\}\n@media \(max-width:760px\)\{\.bhome\{[^}]*\}\}\n@media \(max-width:600px\)\{\.bhome\{[^}]*\}\}\n")

NEW_CSS = """
/* quick links next to the logo */
.bnav{display:flex;align-items:center;gap:6px;flex:0 0 auto;min-width:0}
.bnav a{display:inline-flex;align-items:center;height:30px;padding:0 11px;border-radius:999px;border:1px solid #DDE8D2;background:#F4F8EF;color:#1E4620;font-size:12px;font-weight:800;line-height:1;white-space:nowrap;text-decoration:none}
.bnav a:hover{background:#E8710A;border-color:#E8710A;color:#fff}
.bnav a.on{background:#1E4620;border-color:#1E4620;color:#fff}
@media (max-width:760px){.bnav{gap:5px}.bnav a{height:27px;padding:0 8px;font-size:10.5px}}
@media (max-width:600px){.bnav{gap:4px}.bnav a{height:25px;padding:0 6px;font-size:9.5px}}
"""


def css_fix(path):
    s = io.open(path, encoding='utf-8').read()
    if '.bnav{' in s:
        return 'already'
    n = OLD_CSS.sub('', s)
    if n == s:
        # fall back: drop any leftover bhome rules line by line
        n = '\n'.join(l for l in s.split('\n') if '.bhome' not in l)
    n = n.rstrip('\n') + '\n' + NEW_CSS
    io.open(path, 'w', encoding='utf-8').write(n)
    return 'ok'


def nav_html(prefix, current):
    items = [('index.html', 'الرئيسية'), ('library.html', 'المكتبة'),
             ('gallery.html', 'المعرض'), ('about.html', 'من نحن')]
    parts = []
    for href, label in items:
        cls = ' class="on"' if href == current else ''
        parts.append('<a%s href="%s%s">%s</a>' % (cls, prefix, href, label))
    return '<nav class="bnav" aria-label="روابط سريعة">' + ''.join(parts) + '</nav>'


BHOME = re.compile(r'[ \t]*<a class="bhome"[^>]*>[^<]*</a>\n')

ok = miss = 0
for f in sorted(glob.glob('preview/*.html')):
    s = io.open(f, encoding='utf-8').read()
    if '<header class="hd">' not in s:
        continue
    name = os.path.basename(f)
    cur = {'index.html': 'index.html', 'about.html': 'about.html', 'gallery.html': 'gallery.html'}.get(name, '')
    nav = nav_html('', cur).replace('href="library.html"', 'href="../library.html"')
    if BHOME.search(s):
        s = BHOME.sub('  ' + nav + '\n', s, count=1)
        ok += 1
    else:
        miss += 1
        print('no bhome in', f)
    io.open(f, 'w', encoding='utf-8').write(s)

# root shell template: root-relative hrefs
s = io.open('about-ref.html', encoding='utf-8').read()
if BHOME.search(s):
    s = BHOME.sub('  ' + nav_html('', '') + '\n', s, count=1)
    io.open('about-ref.html', 'w', encoding='utf-8').write(s)
    ok += 1

print('nav added:', ok, 'missed:', miss)
print('css ref-shell:', css_fix('ref-shell.css'))
print('css preview/index:', css_fix('preview/index.html'))
