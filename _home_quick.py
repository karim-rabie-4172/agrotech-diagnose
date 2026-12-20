# -*- coding: utf-8 -*-
import re

h = open('index.html', encoding='utf-8').read()

# 1) locate the quick-links card
i = h.find('<h4>أقسام سريعة</h4>')
start = h.rfind('<div class="bx">', 0, i)
depth = 0
end = -1
for m in re.finditer(r'<div\b|</div>', h[start:]):
    if m.group(0) == '</div>':
        depth -= 1
        if depth == 0:
            end = start + m.end()
            break
    else:
        depth += 1
block = h[start:end]
h = h[:start] + h[end:]

# 2) insert it as a strip right after the pro-strip section
j = h.find('<section id="pro-strip"')
k = h.find('</section>', j) + len('</section>')
strip = ('<section id="quick-strip" aria-label="أقسام سريعة"><div class="qs-in">'
         + block.replace('<div class="bx">', '<div class="qs-card">')
         + '</div></section>')
h = h[:k] + strip + h[k:]

CSS = """<style id="qs-css">
#quick-strip{padding:14px 14px 4px;background:transparent!important}
#quick-strip .qs-in{max-width:1180px;margin:0 auto}
#quick-strip .qs-card{background:rgba(255,255,255,.05)!important;border:1px solid rgba(255,255,255,.18)!important;border-radius:18px!important;backdrop-filter:blur(12px) saturate(1.2);-webkit-backdrop-filter:blur(12px) saturate(1.2);padding:12px 14px}
#quick-strip h4{margin:0 0 8px;color:#fff!important;font-size:15px!important;text-shadow:0 2px 6px rgba(0,0,0,.7)}
#quick-strip .lks{display:grid;grid-template-columns:1fr 1fr;gap:8px}
#quick-strip .lks a{display:flex;align-items:center;gap:6px;background:rgba(255,255,255,.05)!important;border:1px solid rgba(255,255,255,.16)!important;border-radius:999px!important;padding:9px 12px;color:#fff!important;font-size:13.5px!important;font-weight:800!important;text-decoration:none;text-shadow:0 1px 3px rgba(0,0,0,.7)}
#quick-strip .lks svg{width:15px;height:15px;stroke:#eef7b0;fill:none;stroke-width:2.4}
@media(max-width:380px){#quick-strip .lks{grid-template-columns:1fr}}
</style>"""
h = h.replace('</head>', CSS + '</head>', 1)

LEGIBILITY = """<style id="legib-css">
p,li,span,.lead,.meta,.muted,.ct-t i{color:#f0f7f2!important;text-shadow:0 1px 3px rgba(0,0,0,.75)}
p,li{font-size:15px!important;line-height:1.95!important}
h1,h2,h3,h4,b,strong,.ct-t b{color:#ffffff!important;text-shadow:0 2px 7px rgba(0,0,0,.75)}
h2{font-size:23px!important}h3{font-size:19px!important}
.hero .lead{font-size:16px!important}
a{text-shadow:0 1px 3px rgba(0,0,0,.6)}
</style>"""
h = h.replace('</head>', LEGIBILITY + '</head>', 1)
open('index.html', 'w', encoding='utf-8').write(h)
print('moved', len(block), 'chars; strip at', k)
