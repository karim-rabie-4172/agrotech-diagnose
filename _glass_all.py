# -*- coding: utf-8 -*-
import glob
CSS = """<style id="site-glass-css">
.card,.calc-card,.box,.sec,.sl-row,.gal-card,.lnk,.cal-prod,.am-tr,.faq-item,.step{background:rgba(255,255,255,.60)!important;border:1px solid rgba(255,255,255,.85)!important;backdrop-filter:blur(16px) saturate(1.15);-webkit-backdrop-filter:blur(16px) saturate(1.15);box-shadow:0 8px 22px rgba(6,26,19,.08)!important}
.btn-link,.chip,.faq-link{background:rgba(255,255,255,.55)!important;border:1px solid rgba(255,255,255,.85)!important;backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px);border-radius:999px!important}
</style>"""
n = 0
for f in sorted(glob.glob('*.html')):
    if f.startswith('_') or f.startswith('sample'):
        continue
    h = open(f, encoding='utf-8').read()
    if 'site-glass-css' in h or '</head>' not in h:
        continue
    h = h.replace('</head>', CSS + '</head>', 1)
    open(f, 'w', encoding='utf-8').write(h)
    n += 1
print('site glass', n)
