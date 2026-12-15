# -*- coding: utf-8 -*-
"""Unify the header on every page with the home header (white bar + fixed links strip)."""
import io, glob, os, re, sys

SRC = 'index.html'
s = io.open(SRC, encoding='utf-8').read()
i = s.find('<header class="hd"'); j = s.find('</header>', i)
HDR = s[i:j+9]

st = s.find('<style>'); en = s.find('</style>')
css = s[st+7:en]

def rules(text):
    res=[]; i=0
    while i < len(text):
        k = text.find('{', i)
        if k < 0: break
        sel = text[i:k]
        if sel.strip().startswith('@media'):
            d=1; p=k+1
            while p < len(text) and d:
                if text[p]=='{': d+=1
                elif text[p]=='}': d-=1
                p+=1
            res.append(text[i:p]); i=p
        else:
            p = text.find('}', k)
            res.append(text[i:p+1]); i=p+1
    return res

KEY = ('.hd','.brand','.hwx','.hmenu','.nv','.cta','.agback','.hsearch','.hcam','.hgo','.hsb')
picked=[]
for r in rules(css):
    sel = r.split('{')[0].strip()
    if sel.startswith('@media'):
        inner = r[r.find('{')+1:r.rfind('}')]
        sub = [x for x in rules(inner) if x.split('{')[0].strip().startswith(KEY)]
        if sub: picked.append(sel+'{\n  '+'\n  '.join(x.strip() for x in sub)+'\n}')
    elif sel.startswith(KEY):
        picked.append(r.strip())

LINKS = [('index.html','الرئيسية'),('crops.html','المحاصيل'),('amrad.html','الأمراض'),
         ('deficiency.html','نقص العناصر'),('actives.html','المستحضرات'),('weeds.html','الحشائش'),
         ('library.html','المكتبة'),('about.html','عن أجروتك')]

def active_for(f):
    if f.startswith('crop-'): return 'crops.html'
    if f.startswith('disease-') or f.startswith('group-') or f == 'amrad.html': return 'amrad.html'
    return f

STYLE = '<style id="aguni">\n' + '\n'.join(picked) + """
/* white unified header */
header.hd,header.hd.hd-v3{background:#fff!important;border-bottom:1px solid #E3E9DF!important;box-shadow:0 1px 2px rgba(30,70,32,.06)!important;position:sticky;top:0;z-index:120}
header.hd,header.hd .brand,header.hd .brand b,header.hd .brand i{color:#1E4620!important}
header.hd .agback,header.hd .hcam,header.hd .hmenu{color:#1E4620!important;background:#fff!important;border:1px solid #D7E3D2!important}
header.hd .hwx{background:#EAF3E4!important;color:#1E4620!important;border:1px solid #CFE0C9!important}
header.hd .hsearch input{background:#F4F7F1!important;color:#1E4620!important}
header.hd .hsearch input::placeholder{color:#7B8B7D!important}
header.hd .cta{background:#E8710A!important;color:#fff!important}
header.hd .nv{background:#fff!important;border-top:1px solid #EEF3E8!important}
header.hd .nv a{color:#1E4620!important;border-color:#E1E8DC!important;background:#F4F7F1!important}
header.hd .nv a.on{background:#1E4620!important;color:#fff!important;border-color:#1E4620!important}
/* fixed links strip under the header */
.aglinks{display:grid!important;grid-template-columns:repeat(4,minmax(0,1fr));gap:6px;padding:8px 10px;position:sticky;top:0;z-index:119;background:#fff;border-bottom:1px solid #E3E9DF;box-sizing:border-box;width:100%}
.aglinks a{display:block;text-align:center;padding:7px 4px;font-size:11.5px;font-weight:700;color:#1E4620;text-decoration:none;border-radius:999px;background:#F4F7F1;border:1px solid #E1E8DC;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.aglinks a.on{background:#1E4620;color:#fff;border-color:#1E4620}
@media(min-width:760px){.aglinks{grid-template-columns:repeat(8,minmax(0,1fr))}.aglinks a{font-size:13px}}
</style>"""

JS = """<script id="aguni-js">
(function(){
  var d=document.getElementById('drw'),b=document.getElementById('hmenu');
  if(d&&b){b.addEventListener('click',function(){d.classList.add('open');b.setAttribute('aria-expanded','true');});
    d.addEventListener('click',function(e){if(e.target.closest('[data-close]')){d.classList.remove('open');b.setAttribute('aria-expanded','false');}});
    document.addEventListener('keydown',function(e){if(e.key==='Escape'){d.classList.remove('open');b.setAttribute('aria-expanded','false');}});}
  var w=document.getElementById('hwx');
  if(w){
    var KEY='wx-alx',TTL=15*60*1000;
    function show(t){w.querySelector('b').textContent=Math.round(t);w.hidden=false;}
    var hit=false;
    try{var c=JSON.parse(sessionStorage.getItem(KEY)||'null');if(c&&(Date.now()-c.t)<TTL&&typeof c.v==='number'){show(c.v);hit=true;}}catch(e){}
    if(!hit){
      fetch('https://api.open-meteo.com/v1/forecast?latitude=31.2001&longitude=29.9187&current=temperature_2m&timezone=Africa%2FCairo')
        .then(function(r){return r.json();})
        .then(function(j){var v=j&&j.current&&j.current.temperature_2m;if(typeof v!=='number'){w.hidden=true;return;}
          try{sessionStorage.setItem(KEY,JSON.stringify({v:v,t:Date.now()}));}catch(e){}show(v);})
        .catch(function(){w.hidden=true;});
    }
  }
  document.addEventListener('click',function(e){
    var bk=e.target.closest('.agback'); if(!bk) return;
    e.preventDefault();
    if(history.length>1){history.back();}else{location.href='index.html';}
  });
})();
</script>"""

def nav_html(f):
    act = active_for(f)
    out = ['<nav class="aglinks" aria-label="أقسام الموقع">']
    for href, label in LINKS:
        cls = ' class="on"' if href == act else ''
        out.append('<a href="%s"%s>%s</a>' % (href, cls, label))
    out.append('</nav>')
    return ''.join(out)

SKIP = ('preview-','index-v2','voicetest','prev-','_one','_rows','about-ref','index_prev')
changed=[]; skipped=[]
FILES = sys.argv[1:] or sorted(glob.glob('*.html'))
for f in FILES:
    if f.startswith(SKIP) or f in ('index.html',):
        continue
    t = io.open(f, encoding='utf-8').read()
    if '<header' not in t:
        skipped.append(f); continue
    i = t.find('<header'); j = t.find('</header>', i)
    if j < 0: skipped.append(f); continue
    t = t[:i] + HDR + t[j+9:]
    if 'class="aglinks"' not in t:
        k = t.find('</header>', i) + 9
        t = t[:k] + nav_html(f) + t[k:]
    if 'id="aguni"' not in t:
        t = t.replace('</head>', STYLE + '\n</head>', 1)
    if 'id="aguni-js"' not in t:
        t = t.replace('</body>', JS + '\n</body>', 1)
    io.open(f,'w',encoding='utf-8').write(t)
    changed.append(f)

print('changed', len(changed), 'skipped', len(skipped))
print('skipped sample', skipped[:10])
