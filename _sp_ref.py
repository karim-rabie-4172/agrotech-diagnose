# -*- coding: utf-8 -*-
"""Make the جدول الرش panel match the user's reference screenshot."""
import glob, re

CSS = """<style id="sp-ref-css">
.sp-open .sp-go{flex:0 0 auto;width:34px;height:34px;border-radius:50%!important;display:grid;place-items:center;background:rgba(255,255,255,.16)!important;border:1px solid rgba(255,255,255,.34)!important;transform:none!important}
.sp-open .sp-go svg{width:17px;height:17px;transform:rotate(-90deg)}
.sp-open[aria-expanded="true"] .sp-go svg{transform:rotate(90deg)}
.sp-item{gap:12px!important;padding:12px 13px!important;border-radius:14px!important}
.sp-item-n{display:none!important}
.sp-tog{flex:0 0 auto;width:28px;height:28px;border-radius:50%;background:rgba(255,255,255,.16);border:1px solid rgba(255,255,255,.34);position:relative;display:block}
.sp-tog:before,.sp-tog:after{content:"";position:absolute;left:50%;top:50%;width:11px;height:2px;border-radius:2px;background:#eef7b0;transform:translate(-50%,-50%)}
.sp-tog:after{transform:translate(-50%,-50%) rotate(90deg);transition:transform .18s}
.sp-item.is-open .sp-tog:after{transform:translate(-50%,-50%) rotate(0deg)}
.sp-demo{display:block!important}
</style>"""

JS = """<script>(function(){
function dec(){var ls=document.querySelectorAll('.sp-item');
 for(var i=0;i<ls.length;i++){var el=ls[i];if(el.querySelector('.sp-tog'))continue;
  var t=document.createElement('span');t.className='sp-tog';t.setAttribute('aria-hidden','true');
  el.insertBefore(t,el.firstChild);}}
document.addEventListener('click',function(){setTimeout(dec,40);},true);
if(document.readyState!=='loading')dec();else document.addEventListener('DOMContentLoaded',dec);
setInterval(dec,900);})();</script>"""

n = 0
for f in sorted(glob.glob('crop-*.html')):
    h = open(f, encoding='utf-8').read()
    if 'sp-ref-css' in h or 'id="sp-body"' not in h:
        continue
    h = h.replace('</head>', CSS + '</head>', 1)
    h = h.replace('</body>', JS + '</body>', 1)
    open(f, 'w', encoding='utf-8').write(h)
    n += 1
print('patched', n)
