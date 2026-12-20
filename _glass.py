# -*- coding: utf-8 -*-
import glob
CSS = """<style id="glass-rows-css">
.ct-row{background:rgba(255,255,255,.14)!important;backdrop-filter:blur(16px) saturate(1.15);-webkit-backdrop-filter:blur(16px) saturate(1.15);border:1px solid rgba(255,255,255,.42)!important;box-shadow:0 10px 26px rgba(6,26,19,.12)!important}
.ct-row[open]{background:rgba(255,255,255,.22)!important;border-color:rgba(255,255,255,.55)!important}
.ct-row .ct-body{background:rgba(255,255,255,.10)!important;border-top:1px solid rgba(255,255,255,.35)!important;backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px)}
.ct-tog{background:rgba(255,255,255,.22)!important;border-color:rgba(255,255,255,.45)!important}
.ct-row.sp-item,.sp-item{background:rgba(255,255,255,.10)!important;backdrop-filter:blur(16px) saturate(1.15);-webkit-backdrop-filter:blur(16px) saturate(1.15);border:1px solid rgba(255,255,255,.30)!important}
</style>"""
n = 0
for f in sorted(glob.glob('*.html')):
    if f.startswith('_') or f.startswith('sample'):
        continue
    h = open(f, encoding='utf-8').read()
    if 'glass-rows-css' in h or ('ct-row' not in h and 'sp-item' not in h):
        continue
    if '</head>' not in h:
        continue
    h = h.replace('</head>', CSS + '</head>', 1)
    open(f, 'w', encoding='utf-8').write(h)
    n += 1
print('glass patched', n)
