# -*- coding: utf-8 -*-
import re
h = open('crops.html', encoding='utf-8').read()
css = re.search(r'<style id="ct-css">.*?</style>', open('amrad-crop-tomato.html', encoding='utf-8').read(), re.S).group(0)
LIGHT = """<style id="cr-rows-css">
.ct-row.cc{background:rgba(255,255,255,.14)!important;backdrop-filter:blur(16px) saturate(1.1);border:1px solid rgba(255,255,255,.45)!important;border-radius:14px!important;display:block!important;margin:0 0 9px;padding:0!important}
.ct-row.cc[open]{background:rgba(255,255,255,.22)!important}
.ct-t b{color:#0b2e22!important;font-size:15.5px}
.ct-t i{color:#4b6355!important}
.ct-tog{background:rgba(255,255,255,.28)!important;border-color:rgba(255,255,255,.5)!important}
.ct-tog::before,.ct-tog::after{background:#14503a!important}
.ct-body{border-top:1px solid rgba(255,255,255,.4)!important;padding:10px 13px 12px!important}
.ct-body .top img{width:100%;max-height:190px;object-fit:cover;border-radius:10px}
.ct-body .chip{position:static;display:inline-block;margin:6px 0}
.ct-body ul.meta{margin:6px 0 0;padding:0;list-style:none}
</style>"""
def repl(m):
    seg = m.group(0)
    attrs = re.match(r'<article([^>]*)>', seg).group(1)
    title = re.search(r'<h3>(.*?)</h3>', seg, re.S).group(1).strip()
    top = re.search(r'<div class="top">.*?</div>', seg, re.S)
    chip = re.search(r'<span class="chip[^"]*">(.*?)</span>', seg, re.S)
    meta = re.search(r'<ul class="meta">.*?</ul>', seg, re.S)
    n = re.search(r'<b class="n">(\d+)</b>', seg)
    sub = (chip.group(1).strip() + ' · ' + n.group(1) + ' بطاقة') if chip and n else (chip.group(1).strip() if chip else '')
    body = (top.group(0) if top else '') + (meta.group(0) if meta else '')
    return ('<details class="ct-row cc"%s><summary class="ct-sum">'
            '<span class="ct-t"><b>%s</b><i>%s</i></span><span class="ct-tog" aria-hidden="true"></span></summary>'
            '<div class="ct-body">%s</div></details>' % (attrs, title, sub, body))
h, cnt = re.subn(r'<article class="cc".*?</article>', repl, h, flags=re.S)
h = h.replace('</head>', css + LIGHT + '</head>', 1)
open('crops.html', 'w', encoding='utf-8').write(h)
print('crop rows', cnt)
