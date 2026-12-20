# -*- coding: utf-8 -*-
import glob
CSS = """<style id="ct-tog-fix">
.ct-tog:before{width:11px!important;height:2px!important;background:#14503a!important;transform:translate(-50%,-50%)!important}
.ct-tog:after{width:2px!important;height:11px!important;background:#14503a!important;transform:translate(-50%,-50%)!important}
.ct-row[open] .ct-tog:after,details[open]>.ct-sum .ct-tog:after{height:2px!important;width:11px!important}
</style>"""
n = 0
for f in sorted(glob.glob('*.html')):
    if f.startswith('_') or f.startswith('sample'):
        continue
    h = open(f, encoding='utf-8').read()
    if 'ct-tog-fix' in h or 'ct-tog' not in h or '</head>' not in h:
        continue
    h = h.replace('</head>', CSS + '</head>', 1)
    open(f, 'w', encoding='utf-8').write(h)
    n += 1
print('tog fix', n)
