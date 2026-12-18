# -*- coding: utf-8 -*-
"""Put the giant AGROTECH wordmark (template3 style) on top of the template2 home (version B)."""
import re, os

BASE = '/downloads/hv2/preview2/b'
p = BASE + '/home.html'
s = open(p, encoding='utf-8').read()

# strip any previous injection so re-runs are idempotent
s = re.sub(r'<section class="giant-hero">.*?</section>\n?', '', s, flags=re.S)
s = re.sub(r'<style id="giant-css">.*?</style>', '', s, flags=re.S)

LEAF = ('<svg class="giant-leaf" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">'
        '<path d="M20 4C11 4.5 5 10 5 19c9 0 14.5-6 15-15z"/></svg>')

block = ('<section class="giant-hero"><div class="wrap"><div class="giant-wrap">' + LEAF +
         '<div class="giant" dir="ltr" aria-label="AGROTECH">AGROTECH</div></div></div></section>')

CSS = ('<style id="giant-css">'
       '.giant-hero{padding:18px 0 2px;border-bottom:1px solid var(--line,#e5e7eb);overflow:hidden}'
       '.giant-wrap{position:relative;text-align:center}'
       '.giant{font-family:"Cairo",system-ui,sans-serif;font-weight:900;direction:ltr;white-space:nowrap;'
       'line-height:.95;letter-spacing:-.015em;font-size:min(12.2vw,196px);'
       'background-image:linear-gradient(115deg,#0f5132 0%,#1f7a3d 45%,#4d9f3f 100%);'
       '-webkit-background-clip:text;background-clip:text;color:transparent;'
       '-webkit-text-fill-color:transparent;user-select:none;text-align:center}'
       '.giant-leaf{position:absolute;top:-.4rem;inset-inline-end:2%;width:clamp(22px,3.4vw,48px);'
       'height:auto;color:#4d9f3f;transform:rotate(24deg)}'
       '@media(max-width:760px){.giant-hero{padding:10px 0 0}.giant{font-size:8.4vw;letter-spacing:0}}'
       '</style>')

s = s.replace('</head>', CSS + '</head>', 1)
s = s.replace('<main>', '<main>' + block, 1)
open(p, 'w', encoding='utf-8').write(s)
print('home KB', round(len(s.encode()) / 1024, 1))

# ---- weights for the tomato page ----
css_kb = os.path.getsize(BASE + '/assets/site.css') / 1024
for name in ('tomato', 'home'):
    t = open(BASE + '/' + name + '.html', encoding='utf-8').read()
    srcs = re.findall(r'src="(images/opt/[^"]+)"', t)
    sz = lambda lst: sum(os.path.getsize(os.path.join(BASE, x)) for x in lst if os.path.exists(os.path.join(BASE, x))) / 1024
    eager = re.findall(r'<img(?![^>]*loading="lazy")[^>]*src="(images/opt/[^"]+)"', t)
    print('%s: HTML %.0f KB + CSS %.0f KB | %d imgs (%d eager) | first view %.0f KB | full %.0f KB'
          % (name, len(t.encode()) / 1024, css_kb, len(srcs), len(eager),
             len(t.encode()) / 1024 + css_kb + sz(eager[:24]), len(t.encode()) / 1024 + css_kb + sz(srcs)))
