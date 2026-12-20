# -*- coding: utf-8 -*-
"""Books page: turn the .bk grids into collapsible pill rows with one search box."""
import re

src = 'books.html'
h = open(src, encoding='utf-8').read()
LIGHT = '''.ct-row{background:#fff!important;border:1px solid #e3e0d3!important;border-radius:14px!important}
.ct-row[open]{background:#fbfdf8!important;border-color:#cfe0c6!important}
.ct-t b{color:#0b2e22!important}
.ct-t i{color:#5b6b60!important}
.ct-tog{background:#eef3ea!important;border-color:#cfdcc9!important}
.ct-tog::before,.ct-tog::after{background:#14503a!important}
.ct-body{border-top:1px solid #e9e6d9!important}
.sp-card .ct-row{background:rgba(255,255,255,.07)!important;border-color:rgba(255,255,255,.18)!important}
.sp-card .ct-row[open]{background:rgba(255,255,255,.10)!important;border-color:rgba(238,247,176,.45)!important}
.sp-card .ct-t b{color:#fff!important}
.sp-card .ct-t i{color:#b9cdbf!important}
.sp-card .ct-tog{background:rgba(255,255,255,.13)!important;border-color:rgba(255,255,255,.3)!important}
.sp-card .ct-tog::before,.sp-card .ct-tog::after{background:#eef7b0!important}
.sp-card .ct-body{border-top-color:rgba(255,255,255,.12)!important}
'''
css = re.search(r'<style id="ct-css">.*?</style>', open('amrad-crop-tomato.html', encoding='utf-8').read(), re.S).group(0) + '<style>' + LIGHT + '</style>'

def block_end(s, start, tag='div'):
    """index just after the matching close tag for the element starting at `start`."""
    i = start; depth = 0
    pat = re.compile(r'<div\b|</div>')
    for m in pat.finditer(s, start):
        if m.group(0) == '</div>':
            depth -= 1
            if depth == 0:
                return m.end()
        else:
            depth += 1
    return -1

def parse_bk(seg):
    title = re.search(r'<b>(.*?)</b>', seg, re.S)
    desc = re.search(r'<p>(?!<p class="meta">)(.*?)</p>', seg, re.S)
    meta = re.search(r'<p class="meta">(.*?)</p>', seg, re.S)
    link = re.search(r'<a class="dl".*?</a>', seg, re.S)
    icon = re.search(r'<div class="ic">(.*?)</div>', seg, re.S)
    t = title.group(1).strip() if title else ''
    sub = re.sub(r'<[^>]+>', '', meta.group(1)).strip() if meta else ''
    ic = icon.group(1).strip() if icon else ''
    if ic and ic not in sub: sub = (ic + ' · ' + sub) if sub else ic
    return t, sub, (desc.group(1).strip() if desc else ''), (link.group(0) if link else '')

rows_total = 0
out = []
pos = 0
while True:
    g = h.find('<div class="grid">', pos)
    if g < 0: break
    gend = block_end(h, g)
    seg = h[g:gend]
    rows = []
    p = 0
    while True:
        b = seg.find('<div class="bk">', p)
        if b < 0: break
        bend = block_end(seg, b)
        t, sub, desc, link = parse_bk(seg[b:bend])
        rows.append('<details class="ct-row" data-name="%s"><summary class="ct-sum">'
                    '<span class="ct-t"><b>%s</b><i>%s</i></span><span class="ct-tog" aria-hidden="true"></span>'
                    '</summary><div class="ct-body"><div class="bd">%s%s</div></div></details>'
                    % (t.replace('"', ''), t, sub, desc, link))
        p = bend
    rows_total += len(rows)
    out.append((g, gend, '<div class="ct-rows">' + ''.join(rows) + '</div>'))
    pos = gend

for g, gend, new in reversed(out):
    h = h[:g] + new + h[gend:]

panel = ('<section class="wrap" style="max-width:1100px;margin:18px auto 0;padding:0 14px">'
         '<div class="sp-card"><p class="sp-demo">كل كتاب وملف: اضغط على الصف يفتحلك الوصف وزرار التحميل.</p>'
         '<div class="sp-search"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.6-3.6"/></svg>'
         '<input id="ct-q" type="search" placeholder="دور باسم الكتاب أو الملف..." aria-label="بحث"></div>'
         '<p class="sp-hint">العدد: <b id="ct-cnt">%d</b> ملف</p></div></section>'
         '<script>(function(){var q=document.getElementById("ct-q"),rows=[].slice.call(document.querySelectorAll(".ct-row"));'
         'q.addEventListener("input",function(){var v=q.value.trim(),n=0;rows.forEach(function(r){var m=!v||(r.dataset.name||"").indexOf(v)>-1;'
         'r.classList.toggle("ct-hide",!m);if(m)n++;});document.getElementById("ct-cnt").textContent=n;});})();</script>' % rows_total)

i = h.find('</section>', h.find('aghero'))
h = h[:i+10] + panel + h[i+10:]
h = h.replace('</head>', css + '</head>', 1)
open(src, 'w', encoding='utf-8').write(h)
print('rows:', rows_total, 'grids:', len(out), 'len', len(h))
