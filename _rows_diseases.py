# -*- coding: utf-8 -*-
import re
h = open('diseases.html', encoding='utf-8').read()
css = re.search(r'<style id="ct-css">.*?</style>', open('amrad-crop-tomato.html', encoding='utf-8').read(), re.S).group(0)
LIGHT = """<style id="dz-rows-css">
.ct-row.card{background:#fff!important;border:1px solid #e3e0d3!important;border-radius:14px!important;display:block!important;margin:0 0 8px;padding:0!important}
.ct-row.card[open]{background:#fbfdf8!important;border-color:#cfe0c6!important}
.ct-t b{color:#0b2e22!important;font-size:15px}
.ct-t i{color:#5b6b60!important}
.ct-tog{background:#eef3ea!important;border-color:#cfdcc9!important}
.ct-tog::before,.ct-tog::after{background:#14503a!important}
.ct-body{border-top:1px solid #e9e6d9!important;padding:10px 13px 12px!important}
.ct-body img{max-height:230px;object-fit:contain;border-radius:10px;display:block;margin:0 auto 8px;cursor:zoom-in}
.ct-body .en{color:#5b6b60!important;font-size:12.5px;margin:0 0 6px}
.ct-body .src{color:#8a8574!important;font-size:11.5px;margin:0}
</style>"""
n = 0
def repl(m):
    global n
    seg = m.group(0)
    name = re.search(r'<h3>(.*?)<span', seg, re.S)
    tag = re.search(r'<span class="tag">(.*?)</span>', seg, re.S)
    crop = re.search(r'<p class="meta">(.*?)</p>', seg, re.S)
    img = re.search(r'<img[^>]*>', seg, re.S)
    en = re.search(r'<p class="en">(.*?)</p>', seg, re.S)
    src = re.search(r'<p class="src">(.*?)</p>', seg, re.S)
    attrs = re.match(r'<article([^>]*)>', seg).group(1)
    title = name.group(1).strip() if name else ''
    sub = ' · '.join(x for x in [crop.group(1).strip() if crop else '', tag.group(1).strip() if tag else ''] if x)
    body = (img.group(0) if img else '') + (('<p class="en">' + en.group(1) + '</p>') if en else '') + (('<p class="src">' + src.group(1) + '</p>') if src else '')
    n += 1
    return ('<details class="ct-row card"%s><summary class="ct-sum">'
            '<span class="ct-t"><b>%s</b><i>%s</i></span><span class="ct-tog" aria-hidden="true"></span></summary>'
            '<div class="ct-body">%s</div></details>' % (attrs, title, sub, body))
h = re.sub(r'<article class="card".*?</article>', repl, h, flags=re.S)
h = h.replace('</head>', css + LIGHT + '</head>', 1)
open('diseases.html', 'w', encoding='utf-8').write(h)
print('rows', n)
