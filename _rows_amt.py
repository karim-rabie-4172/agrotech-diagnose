# -*- coding: utf-8 -*-
import glob, re

TABLE = re.compile(r'<table class="am-t[^"]*">(.*?)</table>', re.S)
CSS = """<style id="amt-rows-css">
.ct-row .ct-body .ct-f{display:flex;gap:8px;font-size:12.5px;line-height:1.9;padding:3px 0;border-bottom:1px dashed rgba(255,255,255,.14)}
.ct-row .ct-body .ct-f:last-child{border-bottom:0}
.ct-row .ct-body .ct-f b{flex:0 0 auto;color:#cfe6d6!important;font-weight:800}
.ct-row .ct-body .ct-f span{flex:1 1 auto;color:#ffffff!important}
.ct-row .ct-body .am-act{display:block;color:#eef7b0!important;font-weight:800;font-size:11.5px}
</style>"""

def conv(m):
    inner = m.group(1)
    ths = [re.sub(r'<[^>]+>', '', x).strip() for x in re.findall(r'<th[^>]*>(.*?)</th>', inner, re.S)]
    rows = re.findall(r'<tr>(.*?)</tr>', inner, re.S)
    out = []
    for r in rows:
        cells = re.findall(r'<td[^>]*>(.*?)</td>', r, re.S)
        if not cells:
            continue
        name_cell = cells[0]
        nm = re.sub(r'<[^>]+>', ' ', name_cell).replace('•', '').strip()
        nm = re.sub(r'\s+', ' ', nm)
        act = re.search(r'<span class="am-act">(.*?)</span>', name_cell, re.S)
        act = re.sub(r'<[^>]+>', '', act.group(1)).strip() if act else ''
        body = ''
        for i, c in enumerate(cells[1:], start=1):
            lab = ths[i] if i < len(ths) else ''
            body += '<div class="ct-f"><b>%s</b><span>%s</span></div>' % (lab, re.sub(r'\s+', ' ', c).strip())
        out.append('<details class="ct-row"><summary class="ct-sum"><span class="ct-t"><b>%s</b><i>%s</i></span>'
                   '<span class="ct-tog" aria-hidden="true"></span></summary><div class="ct-body">%s</div></details>'
                   % (nm, act, body))
    if not out:
        return m.group(0)
    return '<div class="ct-rows">' + ''.join(out) + '</div>'

import sys
DRY = '--dry' in sys.argv
files = 0; tables = 0
for f in sorted(glob.glob('*.html')):
    if f.startswith('_') or f.startswith('sample'):
        continue
    h = open(f, encoding='utf-8').read()
    if '<html' not in h or 'am-t' not in h:
        continue
    h2, n = TABLE.subn(conv, h)
    if not n:
        continue
    if 'amt-rows-css' not in h2:
        h2 = h2.replace('</head>', CSS + '</head>', 1)
    if not DRY: open(f, 'w', encoding='utf-8').write(h2)
    files += 1; tables += n
print(('DRY ' if DRY else '')+'files', files, 'tables', tables)
