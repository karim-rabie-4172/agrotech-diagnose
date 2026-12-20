# -*- coding: utf-8 -*-
"""Library page: cards -> collapsible pill rows."""
import re

h = open('library.html', encoding='utf-8').read()
css = re.search(r'<style id="ct-css">.*?</style>', open('amrad-crop-tomato.html', encoding='utf-8').read(), re.S).group(0)
LIGHT = """<style id="lib-rows-css">
.ct-row{background:#fff!important;border:1px solid #e3e0d3!important;border-radius:14px!important;display:block!important;margin:0 0 8px}
.ct-row[open]{background:#fbfdf8!important;border-color:#cfe0c6!important}
.ct-t b{color:#0b2e22!important;font-size:15px}
.ct-t i{color:#5b6b60!important}
.ct-tog{background:#eef3ea!important;border-color:#cfdcc9!important}
.ct-tog::before,.ct-tog::after{background:#14503a!important}
.ct-body{border-top:1px solid #e9e6d9!important;padding:10px 13px 12px!important}
.ct-body .lib-cover{max-height:180px;object-fit:cover;border-radius:10px}
.ct-body p{color:#31423a!important;font-size:13px;line-height:1.8;margin:6px 0 8px}
</style>"""

def block_end(s, start):
    depth = 0
    for m in re.finditer(r'<div\b|</div>', s[start:]):
        if m.group(0) == '</div>':
            depth -= 1
            if depth == 0:
                return start + m.end()
        else:
            depth += 1
    return -1

def row(seg, cls_extra=''):
    t = re.search(r'<h3>(.*?)</h3>', seg, re.S)
    tag = re.search(r'<span class="tag">(.*?)</span>', seg, re.S)
    cnt = re.search(r'<span class="count">(.*?)</span>', seg, re.S)
    d = re.search(r'<p>(.*?)</p>', seg, re.S)
    cover = re.search(r'<img[^>]*class="lib-cover"[^>]*>', seg, re.S)
    acts = re.search(r'<div class="card-actions">.*?</div>', seg, re.S)
    title = t.group(1).strip() if t else ''
    sub = ' · '.join(x for x in [tag.group(1).strip() if tag else '', cnt.group(1).strip() if cnt else ''] if x)
    body = (cover.group(0) if cover else '') + (('<p>' + d.group(1) + '</p>') if d else '') + (acts.group(0) if acts else '')
    return ('<details class="ct-row" data-name="%s"><summary class="ct-sum">'
            '<span class="ct-t"><b>%s</b><i>%s</i></span><span class="ct-tog" aria-hidden="true"></span></summary>'
            '<div class="ct-body">%s</div></details>' % (re.sub(r'"', '', title), title, sub, body))

total = 0
out = []
pos = 0
while True:
    g = h.find('<div class="lib-grid">', pos)
    if g < 0: break
    gend = block_end(h, g)
    seg = h[g:gend]
    rows = []
    p = 0
    while True:
        c = seg.find('<div class="lib-card', p)
        if c < 0: break
        cend = block_end(seg, c)
        rows.append(row(seg[c:cend]))
        p = cend
    total += len(rows)
    out.append((g, gend, '<div class="ct-rows">' + ''.join(rows) + '</div>'))
    pos = gend

for g, gend, new in reversed(out):
    h = h[:g] + new + h[gend:]

REBIND = """<script>(function(){var q=document.getElementById('lib-q');if(!q)return;var nq=q.cloneNode(true);q.parentNode.replaceChild(nq,q);
var rows=[].slice.call(document.querySelectorAll('.ct-row'));
nq.addEventListener('input',function(){var v=nq.value.trim(),n=0;rows.forEach(function(r){var m=!v||(r.dataset.name||'').indexOf(v)>-1;r.classList.toggle('ct-hide',!m);if(m)n++;});});})();</script>"""
h = h.replace('</head>', css + LIGHT + '</head>', 1)
h = h.replace('</body>', REBIND + '</body>', 1)
open('library.html', 'w', encoding='utf-8').write(h)
print('rows:', total, 'grids:', len(out))
