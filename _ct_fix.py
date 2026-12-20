# -*- coding: utf-8 -*-
import glob
CSS = """<style id="ct-fix-css">
.ct-row{height:auto!important;overflow:visible!important;background:rgba(255,255,255,.62)!important;border:1px solid rgba(255,255,255,.85)!important;box-shadow:0 8px 22px rgba(6,26,19,.10)!important;backdrop-filter:blur(18px) saturate(1.2);-webkit-backdrop-filter:blur(18px) saturate(1.2)}
.ct-row[open]{background:rgba(255,255,255,.78)!important;border-color:#cfe0c6!important}
.ct-tog{background:rgba(11,46,34,.10)!important;border:1px solid rgba(11,46,34,.28)!important;width:28px!important;height:28px!important;min-width:28px!important}
.ct-tog:before,.ct-tog:after{background:#14503a!important;width:11px!important;height:2px!important}
.ct-row .ct-body{background:rgba(255,255,255,.42)!important;border-top:1px solid rgba(11,46,34,.10)!important}
.ct-sum{display:flex!important;align-items:center!important;gap:12px!important;width:100%!important;padding:12px 13px!important;cursor:pointer}
.ct-t{flex:1 1 auto!important;display:grid!important;gap:2px!important;text-align:right!important;min-width:0}
.ct-t b{font-size:15px!important;font-weight:900!important;color:#0b2e22!important;line-height:1.5}
.ct-t i{font-size:11.5px!important;font-style:normal!important;color:#4b6355!important}
.ct-row.cc{display:block!important;padding:0!important}
</style>"""
n = 0
for f in sorted(glob.glob('*.html')):
    if f.startswith('_') or f.startswith('sample'):
        continue
    h = open(f, encoding='utf-8').read()
    if 'ct-fix-css' in h or 'ct-row' not in h or '</head>' not in h:
        continue
    h = h.replace('</head>', CSS + '</head>', 1)
    open(f, 'w', encoding='utf-8').write(h)
    n += 1
print('ct-fix', n)
