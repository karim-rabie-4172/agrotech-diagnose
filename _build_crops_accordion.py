# -*- coding: utf-8 -*-
import json,re,html
crops=json.load(open('data/crops.json',encoding='utf-8'))
by={c['key']:c for c in crops}
s=open('crops.html',encoding='utf-8').read()

def esc(x): return html.escape(x or '')

def row(key):
    c=by.get(key)
    if not c: return None
    img='images/heroes/%s.jpg'%key
    desc=c.get('intro') or ''
    pdf=c.get('guidePdf') or ''
    cnt=''
    for d in (c.get('cardData') or []):
        if d.get('pdf')==pdf and d.get('count'): cnt=d['count']; break
    if pdf:
        acts=('<div class="acc-acts"><a class="acc-b" href="%s" target="_blank" rel="noopener">عرض PDF</a>'
              '<a class="acc-b acc-dl" href="%s" download>تحميل PDF%s</a></div>'%(esc(pdf),esc(pdf),(' · '+esc(cnt)) if cnt else ''))
    else:
        acts='<p class="acc-none">ملف PDF غير متوفر</p>'
    return ('<div class="acc-row" data-k="%s"><button type="button" class="acc-btn" aria-expanded="false">'
            '<span class="acc-name">%s</span><i class="acc-ico" aria-hidden="true"></i></button>'
            '<div class="acc-panel" hidden>'
            '<img class="acc-img" src="%s" alt="%s" loading="lazy" decoding="async" onerror="this.remove()">'
            '<p class="acc-desc">%s</p>%s'
            '<a class="acc-page" href="crop-%s.html">صفحة المحصول كاملة (الحشائش والأمراض والمستحضرات)</a>'
            '</div></div>')%(esc(key),esc(c['name']),esc(img),esc(c['name']),esc(desc),acts,esc(key))

def repl(m):
    inner=m.group(1)
    hrefs=re.findall(r'<a class="crop-chip[^"]*" href="crop-([a-z0-9-]+)\.html',inner)
    rows=[r for r in (row(k) for k in hrefs) if r]
    return '<div class="crop-grid acc-list">'+''.join(rows)+'</div>'

new,n=re.subn(r'<div class="crop-grid">(.*?)</div>',repl,s,flags=re.S)
print('grids replaced:',n)
css='''<style id="acc-css">
.acc-list{display:block!important;grid-template-columns:none!important;gap:8px}
.acc-row{background:#f7f5ee;border:1px solid #e0dbcb;border-radius:14px;overflow:hidden;margin:0 0 8px}
.acc-btn{width:100%;display:flex;align-items:center;justify-content:space-between;gap:10px;background:none;border:0;padding:13px 14px;font:inherit;font-size:15px;font-weight:900;color:#0b2e22;cursor:pointer;text-align:right}
.acc-ico{width:9px;height:9px;border-right:2px solid #0b2e22;border-bottom:2px solid #0b2e22;transform:rotate(45deg);transition:transform .2s;flex:0 0 auto;margin-top:-3px}
.acc-row.open .acc-ico{transform:rotate(-135deg);margin-top:4px}
.acc-row.open{background:#fff}
.acc-panel{padding:0 14px 14px}
.acc-img{width:100%;height:150px;object-fit:cover;border-radius:12px;display:block;margin:0 0 9px}
.acc-desc{margin:0 0 9px;font-size:13.5px;line-height:1.8;color:#3a5a4a;font-weight:600}
.acc-acts{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 9px}
.acc-b{background:#0b2e22;color:#fff;border-radius:999px;padding:9px 14px;font-size:12.5px;font-weight:800;text-decoration:none;display:inline-block}
.acc-b.acc-dl{background:#c9a227;color:#0b2e22}
.acc-none{margin:0 0 9px;font-size:12.5px;color:#8a8f7f;font-weight:700}
.acc-page{display:inline-block;font-size:12.5px;font-weight:800;color:#1f7a4d;text-decoration:none;border-bottom:1px dashed #9dc0a9;padding-bottom:1px}
</style>
<script>
(function(){
  function init(){
    var rows=document.querySelectorAll('.acc-row');
    for(var i=0;i<rows.length;i++){
      (function(r){
        var b=r.querySelector('.acc-btn'), p=r.querySelector('.acc-panel');
        if(!b||!p) return;
        b.addEventListener('click',function(){
          var open=r.classList.toggle('open');
          b.setAttribute('aria-expanded',open?'true':'false');
          p.hidden=!open;
        });
      })(rows[i]);
    }
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',init); else init();
})();
</script>
'''
if '<style id="acc-css">' in new:
    new=re.sub(r'<style id="acc-css">.*?</script>\n','',new,flags=re.S)
new=new.replace('</body>',css+'</body>',1)
open('crops.html','w',encoding='utf-8').write(new)
print('rows:',new.count('acc-row" data-k='))
