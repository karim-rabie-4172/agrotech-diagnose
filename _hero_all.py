# -*- coding: utf-8 -*-
"""Give each page a hero band whose photo matches that page's own subject."""
import re, sys

RULES = {
    'amrad.html':   dict(img='images/amrad/b2-tomato-2.webp', pos='center 40%'),
    'about.html':   dict(img='images/heroes-sec/about.webp',  pos='center 45%'),
    'contact.html': dict(img='images/heroes/wheat.jpg',       pos='center 50%'),
}


PHERO_CSS = """<style id="ph-hero-css">
.ph-hero{position:relative;background-size:cover;background-position:center;background-repeat:no-repeat;color:#fff;min-height:340px;display:flex;align-items:flex-end;padding:calc(var(--hd-h,120px) + 24px) 0 30px}
.ph-hero .wrap{width:min(1100px,94vw);margin-inline:auto;position:relative;z-index:2;text-align:right}
.ph-hero .bc{color:#fff!important;font-size:12.5px;font-weight:800;margin:0 0 10px;text-align:right;text-shadow:0 1px 6px rgba(0,0,0,.6)}
.ph-hero .bc a{color:#fff!important;text-decoration:none}
.ph-hero h1{color:#fff!important;font-size:34px;line-height:1.3;font-weight:900;margin:0 0 10px;text-align:right;text-shadow:0 2px 14px rgba(0,0,0,.5)}
.ph-hero .ph-kick{display:inline-block;align-self:flex-start;margin:0 0 10px;font-size:12.5px;font-weight:800;color:#F4E6B8;background:rgba(255,255,255,.14);border:1px solid rgba(255,255,255,.28);padding:4px 11px;border-radius:999px}
.ph-hero .ph-lead{color:#E6F0E8!important;font-size:15px;line-height:1.9;margin:0;max-width:820px;text-align:right;text-shadow:0 1px 10px rgba(0,0,0,.5)}
@media(max-width:620px){.ph-hero{min-height:300px;padding:calc(var(--hd-h,110px) + 16px) 0 22px}.ph-hero h1{font-size:24px}.ph-hero .ph-lead{font-size:13px;line-height:1.85}}
</style>"""

HERO = ('<section class="ph-hero ph-hero--img" style="background-image:linear-gradient(180deg,rgba(10,30,18,.18),rgba(10,30,18,.66)),url(\'%s\');background-position:%s">'
        '<div class="wrap">\n  <div class="bc">%s</div>\n  <h1>%s</h1>\n  %s%s</div></section>\n')

def build(path, cfg):
    h = open(path, encoding='utf-8').read()
    if 'ph-hero' in h:
        print(path, 'already has a hero - skipped'); return
    crumb = re.search(r'<nav class="crumb">(.*?)</nav>', h, re.S).group(1)
    bc = re.sub(r'<a [^>]*>', '', crumb)
    bc = re.sub(r'</a>', '', bc)
    bc = re.sub(r'<span>([^<]*)</span>', r'\1', bc)
    bc = re.sub(r'\s+', ' ', bc).strip()
    h1 = re.search(r'<h1>(.*?)</h1>', h, re.S).group(1).strip()
    sub = re.search(r'<div class="sub">(.*?)</div>', h, re.S)
    sub = sub.group(1).strip() if sub else ''
    pgh = h.find('<div class="pgh">')
    p = re.search(r'<p>(.*?)</p>', h[pgh:], re.S)
    lead = p.group(1).strip() if p else ''
    hero = HERO % (cfg['img'], cfg['pos'], bc, h1,
                   ('<div class="ph-kick">%s</div>' % sub) if sub else '',
                   ('<p class="ph-lead">%s</p>' % lead) if lead else '')
    # insert hero right before the page main
    mi = h.find('<main class="pg"')
    assert mi > 0
    h = h[:mi] + hero + h[mi:]
    # drop the duplicate breadcrumb + heading, keep the rest of the .pgh block
    h = re.sub(r'<nav class="crumb">.*?</nav>\s*', '', h, count=1, flags=re.S)
    h = re.sub(r'<div><h1>.*?</h1>\s*(<div class="sub">.*?</div>)?\s*(<p>.*?</p>)?</div>\s*', '', h, count=1, flags=re.S)
    if 'ph-hero-css' not in h:
        h = h.replace('</head>', PHERO_CSS + '</head>', 1)
    open(path, 'w', encoding='utf-8').write(h)
    print(path, 'hero added ->', cfg['img'])

for path, cfg in RULES.items():
    build(path, cfg)
