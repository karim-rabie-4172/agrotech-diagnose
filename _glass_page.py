# -*- coding: utf-8 -*-
import re, sys, glob

def hero_of(h):
    m = re.search(r"\.ph-hero[^{]*\{[^}]*url\(['\"]?([^'\")]+)", h)
    if m: return m.group(1)
    m = re.search(r'class="ph-hero"[^>]*style="[^"]*url\(([^)]+)\)', h)
    if m: return m.group(1).strip('\'"')
    m = re.search(r'images/heroes/[a-z0-9_-]+\.(?:webp|jpg|png)', h)
    return m.group(0) if m else ''

CSS = """<style id="gx-glass-page">
body{background:#07180f!important;color:#eaf3ec!important}
.ct-rows{background:linear-gradient(180deg,rgba(6,26,19,.66),rgba(6,26,19,.80)),url('__IMG__') center/cover!important;border-radius:20px!important;padding:12px!important;box-shadow:0 20px 44px rgba(0,0,0,.34)!important;border:1px solid rgba(255,255,255,.14)!important}
.ct-row{background:rgba(255,255,255,.10)!important;border:1px solid rgba(255,255,255,.30)!important;backdrop-filter:blur(22px) saturate(1.3)!important;-webkit-backdrop-filter:blur(22px) saturate(1.3)!important;box-shadow:0 12px 30px rgba(0,0,0,.28)!important}
.ct-row[open]{background:rgba(255,255,255,.17)!important;border-color:rgba(255,255,255,.42)!important}
.ct-t b{color:#fff!important}.ct-t i{color:#cfe2d4!important}
.ct-tog{background:rgba(255,255,255,.18)!important;border:1px solid rgba(255,255,255,.45)!important}
.ct-tog:before,.ct-tog:after{background:#eef7b0!important}
.ct-row .ct-body{background:rgba(6,28,19,.30)!important;border-top:1px solid rgba(255,255,255,.20)!important}
.ct-row .ct-body *{color:#e9f2eb!important}
.ct-row .ct-body .am-act,.ct-row .ct-body .ct-f b{color:#a9e6bd!important}
h1,h2,h3,h4,.gh,.lead,p,li,.count{color:#e9f2eb!important}
h2,h3,.gh{color:#f4e4b6!important}
</style>"""

JS = """<script>(function(){
function kill(){document.querySelectorAll('body *').forEach(function(el){
 if(el.closest('.ct-body')||el.closest('.hg')||el.closest('svg')||el.tagName==='IMG')return;
 var bg=getComputedStyle(el).backgroundColor,m=bg.match(/rgba?\\((\\d+), (\\d+), (\\d+)(?:, ([\\d.]+))?\\)/);
 if(!m)return;var r=+m[1],g=+m[2],b=+m[3],a=m[4]===undefined?1:+m[4];
 if(a>0.15&&r>195&&g>190&&b>175){el.style.setProperty('background-color','transparent','important');el.style.setProperty('background-image','none','important');}
});}
if(document.readyState!=='loading')kill();else document.addEventListener('DOMContentLoaded',kill);
setTimeout(kill,700);setTimeout(kill,1600);})();</script>"""

for f in sys.argv[1:]:
    h = open(f, encoding='utf-8').read()
    img = hero_of(h)
    h = re.sub(r'<style id="gx-glass-page">.*?</style>', '', h, flags=re.S)
    h = re.sub(r'<style id="gx-dark-css">.*?</style>', '', h, flags=re.S)
    h = re.sub(r'<style id="gx-dark2">.*?</style>', '', h, flags=re.S)
    h = re.sub(r'<div id="gx-bg" aria-hidden="true"></div>', '', h)
    h = re.sub(r'<script>\(function\(\)\{\nfunction kill.*?</script>', '', h, flags=re.S)
    h = h.replace('</head>', CSS.replace('__IMG__', img) + '</head>', 1)
    h = h.replace('</body>', JS + '</body>', 1)
    open(f, 'w', encoding='utf-8').write(h)
    print(f, '->', img)
