# -*- coding: utf-8 -*-
import glob, re, sys
CSS = """<style id="site-final-glass">
.pg-card,.pg-btn,.pg-chip,.plan-row,.plan-n,.plan-sel,.res-warn-box,.cal-prod,.cal-note,.cal-empty,.pro-links a,.pro-links-t,.tb-wrap,.tbl-wrap,.table-wrap{background:rgba(255,255,255,.06)!important;border:1px solid rgba(255,255,255,.18)!important;color:#fff!important;box-shadow:none!important;backdrop-filter:blur(12px) saturate(1.2)!important;-webkit-backdrop-filter:blur(12px) saturate(1.2)!important}
.pg-card h2,.pg-card h3,.pg-row,.pg-row b,.pg-mut,.pg-tbl,.pg-tbl th,.pg-tbl td,.plan-s,.cal-note,.cal-empty,.pro-links a,.pro-links-t,.sp-search input{color:#ffffff!important}
.pg-row,.pg-mut,.cal-note,.muted,.plan-s{color:#dbe9df!important}
.pg-tbl th,.pg-tbl td,table td,table th{border-color:rgba(255,255,255,.18)!important}
.pg-tbl th,table th{background:rgba(255,255,255,.10)!important;color:#fff!important}
table,thead,tbody,tr,td,th{background:transparent!important;color:#ffffff!important}
select,input[type=text],input[type=number],input[type=search],input[type=date],textarea{background:rgba(255,255,255,.10)!important;border:1px solid rgba(255,255,255,.26)!important;color:#ffffff!important}
select option{background:#0b2e22!important;color:#ffffff!important}
</style>"""
DRY = '--dry' in sys.argv
n = 0
for f in sorted(glob.glob('*.html')):
    if f.startswith('_'):
        continue
    s = open(f, encoding='utf-8').read()
    if '<html' not in s.lower() or 'site-final-glass' in s or '</head>' not in s:
        continue
    s = s.replace('</head>', CSS + '</head>', 1)
    if not DRY:
        open(f, 'w', encoding='utf-8').write(s)
    n += 1
print(('DRY ' if DRY else '') + 'pages', n)
