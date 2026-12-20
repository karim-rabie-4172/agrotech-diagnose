# -*- coding: utf-8 -*-
import glob
CSS = """<style id="dz-glass-css">
section.library-page>.wrap,section.library-page .wrap{background:rgba(255,255,255,.16)!important;backdrop-filter:blur(18px) saturate(1.1);-webkit-backdrop-filter:blur(18px) saturate(1.1);border:1px solid rgba(255,255,255,.45)!important;border-radius:20px!important;box-shadow:0 18px 44px rgba(6,26,19,.14)!important;padding:14px 14px 18px!important;margin-top:14px!important}
section.library-page .refs-wrap{background:rgba(255,255,255,.12)!important;border:1px solid rgba(255,255,255,.38)!important;border-radius:14px!important}
section.library-page .sl-row{background:rgba(255,255,255,.12)!important;border:1px solid rgba(255,255,255,.38)!important;border-radius:14px!important;backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px)}
section.library-page .crop-index a{background:rgba(255,255,255,.18)!important;border:1px solid rgba(255,255,255,.42)!important;backdrop-filter:blur(12px)}
.refs-table thead th:first-child,.refs-table tbody td:first-child{color:#2f9e5f!important;font-weight:900!important}
.refs-table tbody td:first-child{background:rgba(47,158,95,.10)!important}
</style>"""
JS = """<script>(function(){
function fix(){var ts=document.querySelectorAll('table.refs-table');
 for(var t=0;t<ts.length;t++){var tb=ts[t];
  var ths=tb.querySelectorAll('thead tr th');
  var idx=-1;for(var i=0;i<ths.length;i++){if(ths[i].textContent.indexOf('المادة الفعالة')>-1){idx=i;break;}}
  if(idx>0){tb.querySelectorAll('tr').forEach(function(tr){
    var cells=tr.children; if(cells.length<=idx)return;
    var c=cells[idx]; tr.insertBefore(c,tr.children[0]);
  });}
 }}
if(document.readyState!=='loading')fix();else document.addEventListener('DOMContentLoaded',fix);
setTimeout(fix,600);})();</script>"""
n = 0
for f in sorted(glob.glob('disease-*.html')):
    h = open(f, encoding='utf-8').read()
    if 'dz-glass-css' in h or '</head>' not in h:
        continue
    h = h.replace('</head>', CSS + '</head>', 1)
    h = h.replace('</body>', JS + '</body>', 1) if '</body>' in h else h + JS
    open(f, 'w', encoding='utf-8').write(h)
    n += 1
print('disease glass', n)
