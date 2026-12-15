# -*- coding: utf-8 -*-
"""Rebuild amrad.html + library.html on the approved light system (from about.html)."""
import io, re

def read(p): return io.open(p, encoding='utf-8').read()
def write(p, s): io.open(p, 'w', encoding='utf-8').write(s)

about = read('about.html')
head = about[:about.index('</head>')]
LIGHT_CSS = '\n'.join(m.group(0) for m in re.finditer(r'<style>.*?</style>', head, re.S))
i = about.index('<div class="tb">'); j = about.index('</header>') + len('</header>')
SHELL_TOP = about[i:j]
i = about.index('<footer class="ft">'); j = about.index('</footer>') + len('</footer>')
SHELL_FOOT = about[i:j]

EXTRA = """<style>
.am-wrap{margin-top:4px}
.am-tab{border-width:1.5px!important;border-color:#E6EAE4!important;color:#1E4620!important;box-shadow:none!important;border-radius:14px!important;padding:14px 12px!important}
.am-tab b{font-size:15px!important}
.am-tab[aria-selected="true"]{background:#1E4620!important;border-color:#1E4620!important;color:#fff!important}
.am-tab[aria-selected="true"] span{color:#D8E6D3!important}
.am-back{border-color:#E6EAE4!important;color:#1E4620!important}
.ft{margin-top:26px}
</style>"""

def nav_on(href):
    s = SHELL_TOP.replace('<a class="on" href="about.html">عن أجروتك</a>', '<a href="about.html">عن أجروتك</a>')
    return s.replace('<a href="%s">' % href, '<a class="on" href="%s">' % href, 1)

def page_head(crumb, h1, sub, lead):
    return ('<main class="pg"><div class="wrap">\n'
            '  <nav class="crumb"><a href="index.html">الرئيسية</a><span>/</span><span>%s</span></nav>\n'
            '  <div class="pgh"><div><h1>%s</h1><div class="sub">%s</div><p>%s</p></div>\n'
            '  <a class="back" href="index.html">العودة للرئيسية <svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"><path d="M10 5l7 7-7 7"/></svg></a></div>\n'
            '</div>\n') % (crumb, h1, sub, lead)

PAGES = {
    'amrad.html': ('amrad.html', 'الأمراض', 'دليل الأمراض والآفات', 'تشخيص بالصورة والعرض',
                   '٢٠٥٩ بطاقة: الأعراض، برنامج المكافحة، والمواد الفعالة المسجّلة لكل محصول.'),
    'library.html': ('library.html', 'المكتبة', 'المكتبة', 'أدلة ومقالات وكتب',
                     'كل كتيّب ومقال عن المحاصيل والأمراض، جاهز للتحميل.'),
}

for fn, (nav, crumb, h1, sub, lead) in PAGES.items():
    s = read(fn)
    s = re.sub(r'<body[^>]*>', '<body>', s, count=1)
    i = s.index('<body>') + len('<body>')
    j = s.index('</header>') + len('</header>')
    s = s[:i] + '\n' + nav_on(nav) + '\n' + s[j:]
    s = s.replace('</header>\n</div>', '</header>', 1)
    m = re.search(r'<section class="ph-hero gh-hero".*?</section>', s, re.S)
    s = s[:m.start()] + page_head(crumb, h1, sub, lead) + s[m.end():]
    # drop the legacy "disease of the day" widget (its CSS lived in the legacy header sheets)
    s = re.sub(r'<details class="hd-dayblk".*?</details>\s*', '', s, flags=re.S)
    fi = s.index('<footer class="ft">')
    s = s[:fi] + '</main>\n\n' + SHELL_FOOT + s[s.index('</footer>') + len('</footer>'):]
    # legacy global/header sheets: they fight the light shell
    for css in ('styles.css?v=567', 'shop.css', 'shell-fix.css', 'shell.css?v=1', 'home-header-v3.css?v=3', 'hd-clear.css?v=1'):
        s = re.sub(r'<link rel="stylesheet" href="%s">\s*' % re.escape(css), '', s, 1)
    # legacy full-page style block in head (old green design)
    head_end = s.index('</head>')
    headpart, bodypart = s[:head_end], s[head_end:]
    headpart = re.sub(r'<style>.*?</style>',
                      lambda m: '' if ('.dcard' in m.group(0) or '.b1{' in m.group(0) or '.dg{' in m.group(0)) else m.group(0),
                      headpart, flags=re.S)
    s = headpart + bodypart
    # light CSS + touch-ups last, so they win
    s = s.replace('</body>', LIGHT_CSS + '\n' + EXTRA + '\n</body>', 1)
    write(fn, s)
    print('rebuilt', fn, len(s), 'pgh:', '.pgh{' in s, 'tb:', s.count('class="tb"'))

# keep the day-block injector off these two pages
t = read('_apply_dayblk.py')
old = "if b.startswith(SKIP) or b=='index.html':"
if old in t:
    write('_apply_dayblk.py', t.replace(old, "if b.startswith(SKIP) or b in ('index.html','amrad.html','library.html'):", 1))
    print('dayblk skip updated')
else:
    print('dayblk pattern:', [l for l in t.split('\n') if 'SKIP' in l][:3])
