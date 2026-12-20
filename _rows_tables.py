# -*- coding: utf-8 -*-
"""Convert data tables site-wide into reference pill rows (name right, small sub line, circle toggle)."""
import glob, re, sys

SHARED = """<style id="tblrows-css">
.ct-rows{display:grid;gap:8px;padding:2px;margin:12px 0}
.ct-row{background:rgba(255,255,255,.07)!important;border:1px solid rgba(255,255,255,.18)!important;border-radius:14px!important;overflow:hidden;display:block;margin:0}
.ct-row[open]{background:rgba(255,255,255,.10)!important;border-color:rgba(238,247,176,.45)!important}
.ct-sum{display:flex;direction:rtl;align-items:center;gap:10px;cursor:pointer;padding:12px 13px!important;list-style:none}
.ct-sum::-webkit-details-marker{display:none}
.ct-t{flex:1 1 auto;display:grid;gap:3px;min-width:0;text-align:right}
.ct-t b{font-size:15px;color:#fff!important;font-weight:900;line-height:1.4}
.ct-t i{font-size:11.5px;font-style:normal;color:#b9cdbf!important;line-height:1.6}
.ct-tog{flex:0 0 auto;width:30px;height:30px;border-radius:50%;background:rgba(255,255,255,.13);border:1px solid rgba(255,255,255,.3);position:relative}
.ct-tog::before,.ct-tog::after{content:"";position:absolute;left:50%;top:50%;background:#eef7b0;border-radius:2px;transform:translate(-50%,-50%)}
.ct-tog::before{width:11px;height:2px}
.ct-tog::after{width:2px;height:11px}
.ct-row[open] .ct-tog::after{display:none}
.ct-row.plain .ct-tog{display:none}
.ct-body{padding:0 13px 14px;border-top:1px solid rgba(255,255,255,.12);margin-top:2px}
.ct-body .ct-f{display:flex;gap:8px;font-size:12.5px;line-height:1.9;padding:3px 0;border-bottom:1px dashed rgba(255,255,255,.14)}
.ct-body .ct-f:last-child{border-bottom:0}
.ct-body .ct-f b{flex:0 0 auto;color:#b9cdbf!important;font-weight:800}
.ct-body .ct-f span{flex:1 1 auto;color:#eef7ea!important}
@media(max-width:620px){.ct-t b{font-size:14px}}
</style>"""

def clean(s):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', s)).strip()

TABLE = re.compile(r'<table([^>]*)>(.*?)</table>', re.S)

def conv(m):
    attrs, inner = m.group(1), m.group(2)
    if 'ct-row' in inner:
        return m.group(0)
    ths = [clean(x) for x in re.findall(r'<th[^>]*>(.*?)</th>', inner, re.S)]
    rows = re.findall(r'<tr[^>]*>(.*?)</tr>', inner, re.S)
    out = []
    for r in rows:
        cells = re.findall(r'<td([^>]*)>(.*?)</td>', r, re.S)
        if not cells:
            continue
        labels = [(re.search(r'data-l="([^"]*)"', a).group(1) if re.search(r'data-l="([^"]*)"', a) else '') for a, _ in cells]
        if len(cells) == 1:
            lab = labels[0] or 'تفصيل'
            out.append('<div class="ct-row plain"><div class="ct-sum"><span class="ct-t"><b>%s</b><i>%s</i></span></div></div>'
                       % (lab, cells[0][1].strip()))
            continue
        nm = clean(cells[0][1])
        sub = clean(cells[1][1])
        skip = {0, 1}
        if len(cells) >= 5 and clean(cells[3][1]):
            sub = sub + ' · ' + clean(cells[3][1]); skip.add(3)
        body = ''
        for i, (a, c) in enumerate(cells):
            if i in skip:
                continue
            lab = ths[i] if i < len(ths) and ths[i] else (labels[i] or '')
            val = c.strip()
            if not val:
                continue
            body += '<div class="ct-f"><b>%s</b><span>%s</span></div>' % (lab, val)
        tog = '<span class="ct-tog" aria-hidden="true"></span>'
        if body:
            out.append('<details class="ct-row"><summary class="ct-sum"><span class="ct-t"><b>%s</b><i>%s</i></span>%s</summary>'
                       '<div class="ct-body">%s</div></details>' % (nm, sub, tog, body))
        else:
            out.append('<div class="ct-row plain"><div class="ct-sum"><span class="ct-t"><b>%s</b><i>%s</i></span></div></div>' % (nm, sub))
    if not out:
        return m.group(0)
    return '<div class="ct-rows">' + ''.join(out) + '</div>'

dry = '--dry' in sys.argv
files = tabs = 0
for f in sorted(glob.glob('*.html')):
    if f.startswith('_') or f.startswith('sample'):
        continue
    h = open(f, encoding='utf-8').read()
    if '<html' not in h:
        continue
    h2, n = TABLE.subn(conv, h)
    if not n:
        continue
    if 'tblrows-css' not in h2:
        h2 = h2.replace('</head>', SHARED + '</head>', 1)
    files += 1; tabs += n
    if not dry:
        open(f, 'w', encoding='utf-8').write(h2)
print('dry' if dry else 'written', 'files', files, 'tables', tabs)
