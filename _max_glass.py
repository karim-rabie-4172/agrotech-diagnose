# -*- coding: utf-8 -*-
import re, sys, glob

def hero_of(h):
    for pat in [r"\.ph-hero[^{]*\{[^}]*url\(['\"]?([^'\")]+)",
                r'class="ph-hero"[^>]*style="[^"]*url\(([^)]+)\)',
                r'images/hero-home\.(?:webp|jpg|png)',
                r'images/heroes-sec/[a-z0-9_-]+\.(?:webp|jpg|png)',
                r'images/heroes/[a-z0-9_-]+\.(?:webp|jpg|png)']:
        m = re.search(pat, h)
        if m:
            return m.group(1) if m.groups() else m.group(0)
    return ''

CSS = """<style id="gx-max-glass">
body{background:#04140e!important}
#gx-bg{position:fixed;inset:0;z-index:0;pointer-events:none;background:linear-gradient(180deg,rgba(4,20,14,.50) 0%,rgba(4,20,14,.66) 45%,rgba(4,20,14,.74) 100%),url('__IMG__') center/cover no-repeat;filter:blur(4px) saturate(1.08);transform:scale(1.05)}
body>*:not(#gx-bg):not(script):not(style){position:relative;z-index:1}
.ct-row,.ct-rows,.card,.lnk,.bk,.calc-card,.sl-row,.gal-card,.am-tr,.box,.sec,.calc-out,.stat,.svc-card,.band-in,.thumb{background:rgba(255,255,255,.045)!important;border:1px solid rgba(255,255,255,.16)!important;backdrop-filter:blur(12px) saturate(1.25)!important;-webkit-backdrop-filter:blur(12px) saturate(1.25)!important;box-shadow:none!important}
.ct-row[open]{background:rgba(255,255,255,.075)!important;border-color:rgba(255,255,255,.24)!important}
.ct-t b,.card b,.lnk b,.bk b,h1,h2,h3,h4,.stat b,.svc-card b{color:#ffffff!important;text-shadow:0 1px 3px rgba(0,0,0,.55)}
.ct-t i,.meta,.muted,p,li,span{color:#dbe9df!important}
.ct-tog{background:rgba(255,255,255,.10)!important;border:1px solid rgba(255,255,255,.28)!important}
.ct-tog:before,.ct-tog:after{background:#eef7b0!important}
.ct-row .ct-body{background:rgba(255,255,255,.03)!important;border-top:1px solid rgba(255,255,255,.12)!important}
section,div.wrap{background:transparent!important}
</style>"""

JS = """<script>(function(){
function kill(){document.querySelectorAll('body *').forEach(function(el){
 if(el.closest('.ct-body')||el.closest('.hg')||el.tagName==='IMG'||el.tagName==='SVG')return;
 var bg=getComputedStyle(el).backgroundColor,m=bg.match(/rgba?\\((\\d+), (\\d+), (\\d+)(?:, ([\\d.]+))?\\)/);
 if(!m)return;var r=+m[1],g=+m[2],b=+m[3],a=m[4]===undefined?1:+m[4];
 if(a>0.15&&r>195&&g>190&&b>175){el.style.setProperty('background-color','transparent','important');el.style.setProperty('background-image','none','important');}
});}
if(document.readyState!=='loading')kill();else document.addEventListener('DOMContentLoaded',kill);
setTimeout(kill,700);setTimeout(kill,1800);})();</script>"""

for f in sys.argv[1:]:
    h = open(f, encoding='utf-8').read()
    img = hero_of(h)
    h = re.sub(r'<style id="gx-max-glass">.*?</style>', '', h, flags=re.S)
    h = re.sub(r'<style id="gx-glass-page">.*?</style>', '', h, flags=re.S)
    h = re.sub(r'<style id="gx-dark-css">.*?</style>', '', h, flags=re.S)
    h = re.sub(r'<style id="gx-dark2">.*?</style>', '', h, flags=re.S)
    h = re.sub(r'<div id="gx-bg" aria-hidden="true"></div>', '', h)
    h = re.sub(r'<script>\(function\(\)\{\s*\n?function kill.*?</script>', '', h, flags=re.S)
    h = h.replace('</head>', CSS.replace('__IMG__', img) + '</head>', 1)
    h = h.replace('</body>', JS + '</body>', 1)
    if '<div id="gx-bg"' not in h:
        h = re.sub(r'(<body[^>]*>)', r'\1<div id="gx-bg" aria-hidden="true"></div>', h, count=1)
    open(f, 'w', encoding='utf-8').write(h)
    print(f, '->', img)
