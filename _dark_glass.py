# -*- coding: utf-8 -*-
import re, sys

def hero_of(h):
    m = re.search(r"\.ph-hero[^{]*\{[^}]*url\(['\"]?([^'\")]+)", h)
    if m: return m.group(1)
    m = re.search(r'class="ph-hero"[^>]*style="[^"]*url\(([^)]+)\)', h)
    if m: return m.group(1).strip('\'"')
    m = re.search(r'<img[^>]+class="ph-hero-img"[^>]+src="([^"]+)"', h)
    if m: return m.group(1)
    m = re.search(r'images/heroes/[a-z0-9_-]+\.(?:webp|jpg|png)', h)
    return m.group(0) if m else ''

CSS_T = """<style id="gx-dark-css">
body{background:#07180f!important}
#gx-bg{position:fixed;inset:0;z-index:0;pointer-events:none;background:linear-gradient(180deg,rgba(6,26,19,.70) 0%,rgba(6,26,19,.86) 55%,rgba(6,26,19,.93) 100%),url('__IMG__') center/cover no-repeat;filter:blur(3px) saturate(1.05);transform:scale(1.04)}
body>*:not(#gx-bg):not(.hg):not(.hg-drawer):not(.shell-top):not(script):not(style):not(.wa-fab):not(.chat-fab){position:relative;z-index:1}
section.library-page,.library-page>.wrap,section.library-page .wrap,.wrap{background:transparent!important;border-color:transparent!important;box-shadow:none!important}
.ct-row{background:rgba(8,34,24,.44)!important;border:1px solid rgba(255,255,255,.26)!important;backdrop-filter:blur(20px) saturate(1.25)!important;-webkit-backdrop-filter:blur(20px) saturate(1.25)!important;box-shadow:0 14px 34px rgba(0,0,0,.30)!important}
.ct-row[open]{background:rgba(8,34,24,.58)!important;border-color:rgba(255,255,255,.38)!important}
.ct-t b{color:#ffffff!important}
.ct-t i{color:#c2d8c9!important}
.ct-tog{background:rgba(255,255,255,.16)!important;border:1px solid rgba(255,255,255,.40)!important}
.ct-tog:before,.ct-tog:after{background:#eef7b0!important}
.ct-row .ct-body{background:rgba(6,28,19,.34)!important;border-top:1px solid rgba(255,255,255,.20)!important}
.ct-row .ct-body p,.ct-row .ct-body .ct-f,.ct-row .ct-body span,.ct-row .ct-body b,.ct-row .ct-body li{color:#e6f0e8!important}
.ct-row .ct-body .ct-f b{color:#a9c4b1!important}
.ct-row .ct-body .am-act{color:#9fe3b4!important}
section.library-page h2,section.library-page h3,section.library-page h4,.library-page h2,.library-page h3{color:#f4e4b6!important}
section.library-page p,.library-page p,.library-page li,.library-page .count{color:#dbe8dd!important}
.lib-search input,.ct-search input,#lib-q{background:rgba(255,255,255,.12)!important;color:#fff!important;border:1px solid rgba(255,255,255,.30)!important}
.lib-search input::placeholder{color:#b9cdbf!important}
</style>"""

for f in sys.argv[1:]:
    h = open(f, encoding='utf-8').read()
    if 'gx-dark-css' in h:
        continue
    img = hero_of(h)
    h = h.replace('</head>', CSS_T.replace('__IMG__', img) + '</head>', 1)
    h = re.sub(r'(<body[^>]*>)', r'\1<div id="gx-bg" aria-hidden="true"></div>', h, count=1)
    open(f, 'w', encoding='utf-8').write(h)
    print(f, '->', img)
