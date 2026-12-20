# -*- coding: utf-8 -*-
"""Rebuild a crop's disease list as collapsible content rows (design: _t5 spray panel)."""
import re, sys, html

src = sys.argv[1] if len(sys.argv) > 1 else 'amrad-crop-tomato.html'
h = open(src, encoding='utf-8').read()

arts = re.findall(r'<article class="am-card" id="([^"]+)" data-name="([^"]*)">(.*?)</article>', h, re.S)
assert arts, 'no cards found'
print('cards:', len(arts))

rows = []
for cid, name, inner in arts:
    kind = re.search(r'<span class="am-b k">([^<]*)</span>', inner)
    crop = re.search(r'<span class="am-b" style="[^"]*">([^<]*)</span>', inner)
    kind = kind.group(1).strip() if kind else ''
    crop = crop.group(1).strip() if crop else ''
    sub = ' · '.join(x for x in (crop, kind) if x)
    rows.append(
        '<details class="ct-row" id="%s" data-name="%s">'
        '<summary class="ct-sum"><span class="ct-t"><b>%s</b><i>%s</i></span>'
        '<span class="ct-tog" aria-hidden="true"></span></summary>'
        '<div class="ct-body">%s</div></details>' % (cid, name, name, sub, inner))

# reference panel CSS from the prototype
t5 = open('_t5.html', encoding='utf-8').read()
css = ''.join(re.findall(r'\.sp-(?:card|open|ic|tx|go|demo|search|rows|hint|badge|head|back)(?:[^{}]*)\{[^}]*\}', t5))
css += """
.ct-row{background:#fff!important;border:1px solid #e3e0d3!important;border-radius:14px!important}
.ct-row[open]{background:#fbfdf8!important;border-color:#cfe0c6!important}
.ct-t b{color:#0b2e22!important}
.ct-t i{color:#5b6b60!important}
.ct-tog{background:#eef3ea!important;border-color:#cfdcc9!important}
.ct-tog::before,.ct-tog::after{background:#14503a!important}
.ct-body{border-top:1px solid #e9e6d9!important}
.ct-body .am-body h3,.ct-body .am-body h4,.ct-body .bd b{color:#0b2e22!important}
.ct-body .am-body p,.ct-body .am-body li,.ct-body .bd p{color:#31423a!important}
.sp-card .ct-row{background:rgba(255,255,255,.07)!important;border-color:rgba(255,255,255,.18)!important}
.sp-card .ct-row[open]{background:rgba(255,255,255,.10)!important;border-color:rgba(238,247,176,.45)!important}
.sp-card .ct-t b{color:#fff!important}
.sp-card .ct-t i{color:#b9cdbf!important}
.sp-card .ct-tog{background:rgba(255,255,255,.13)!important;border-color:rgba(255,255,255,.3)!important}
.sp-card .ct-tog::before,.sp-card .ct-tog::after{background:#eef7b0!important}
.sp-card .ct-body{border-top-color:rgba(255,255,255,.12)!important}

.sp-card{background:linear-gradient(180deg,rgba(12,44,26,.94),rgba(6,26,16,.96))!important;border:1px solid rgba(255,255,255,.16)!important;border-radius:20px!important;padding:14px 14px 16px!important;box-shadow:0 18px 50px rgba(0,0,0,.35)!important;position:relative;overflow:hidden}
.ct-rows{display:grid;gap:8px;padding:2px}
.ct-row{background:rgba(255,255,255,.07)!important;border:1px solid rgba(255,255,255,.18)!important;border-radius:14px!important;overflow:hidden}
.ct-row[open]{background:rgba(255,255,255,.10)!important;border-color:rgba(238,247,176,.45)!important}
.sp-open{direction:rtl}
.ct-sum{display:flex;direction:rtl;align-items:center;gap:10px;cursor:pointer;padding:12px 13px!important;list-style:none}
.ct-sum::-webkit-details-marker{display:none}
.ct-t{flex:1 1 auto;display:grid;gap:3px;min-width:0;text-align:right}
.ct-t b{font-size:15px;color:#fff!important;font-weight:900;line-height:1.4}
.ct-t i{font-size:11.5px;font-style:normal;color:#b9cdbf!important}
.ct-tog{flex:0 0 auto;width:30px;height:30px;border-radius:50%;background:rgba(255,255,255,.13);border:1px solid rgba(255,255,255,.3);position:relative}
.ct-tog::before,.ct-tog::after{content:"";position:absolute;left:50%;top:50%;background:#eef7b0;border-radius:2px;transform:translate(-50%,-50%)}
.ct-tog::before{width:11px;height:2px}
.ct-tog::after{width:2px;height:11px}
.ct-row[open] .ct-tog::after{display:none}
.ct-body{padding:0 13px 14px;border-top:1px solid rgba(255,255,255,.12);margin-top:2px}
.ct-body .am-body h3,.ct-body .am-body h4{color:#fff!important}
.ct-body .am-body p,.ct-body .am-body li{color:#e8f2ea!important}
.ct-body .am-src{color:#b9cdbf!important}
.ct-body .am-media img{border-radius:12px}
.ct-body table.am-t th{background:rgba(255,255,255,.10)!important;color:#eef7b0!important;border-color:rgba(255,255,255,.18)!important}
.ct-body table.am-t td{color:#eaf3ec!important;border-color:rgba(255,255,255,.14)!important;background:transparent!important}
.ct-body table.am-t td.am-act-col{color:#5EEA8A!important}
.ct-hide{display:none!important}
.sp-card::before{content:"";position:absolute;inset:0 0 auto 0;height:4px;background:linear-gradient(90deg,#7fd3d8,#a8e6a0)}
@media(max-width:620px){.ct-t b{font-size:14px}.sp-card{padding:11px 11px 13px!important}}
"""
css += """.ct-row{background:#fff!important;border:1px solid #e3e0d3!important;border-radius:14px!important}
.ct-row[open]{background:#fbfdf8!important;border-color:#cfe0c6!important}
.ct-t b{color:#0b2e22!important}
.ct-t i{color:#5b6b60!important}
.ct-tog{background:#eef3ea!important;border-color:#cfdcc9!important}
.ct-tog::before,.ct-tog::after{background:#14503a!important}
.ct-body{border-top:1px solid #e9e6d9!important}
.sp-card .ct-row{background:rgba(255,255,255,.07)!important;border-color:rgba(255,255,255,.18)!important}
.sp-card .ct-row[open]{background:rgba(255,255,255,.10)!important;border-color:rgba(238,247,176,.45)!important}
.sp-card .ct-t b{color:#fff!important}
.sp-card .ct-t i{color:#b9cdbf!important}
.sp-card .ct-tog{background:rgba(255,255,255,.13)!important;border-color:rgba(255,255,255,.3)!important}
.sp-card .ct-tog::before,.sp-card .ct-tog::after{background:#eef7b0!important}
.sp-card .ct-body{border-top-color:rgba(255,255,255,.12)!important}
"""
script = """<script id="ct-js">(function(){
var q=document.getElementById('ct-q'),rows=[].slice.call(document.querySelectorAll('.ct-row'));
var cnt=document.getElementById('ct-cnt'),all=rows.length;
function filter(){var v=(q.value||'').trim();var n=0;rows.forEach(function(r){var m=!v||(r.dataset.name||'').indexOf(v)>-1;r.classList.toggle('ct-hide',!m);if(m)n++;});cnt.textContent=n+' من '+all;}
if(q)q.addEventListener('input',filter);
var hd=document.getElementById('ct-head'),box=document.getElementById('ct-rows');
if(hd)hd.addEventListener('click',function(){var open=hd.getAttribute('aria-expanded')==='true';hd.setAttribute('aria-expanded',open?'false':'true');box.hidden=open;hd.querySelector('b').textContent=open?'افتح قائمة الأمراض':'اقفل قائمة الأمراض';});
})();</script>"""

panel = """<div class="sp-card">
 <button type="button" class="sp-open" id="ct-head" aria-expanded="true" aria-controls="ct-rows">
  <span class="sp-ic" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M9 3h6"/><path d="M10 3v6l-5 9a2 2 0 0 0 1.7 3h10.6a2 2 0 0 0 1.7-3l-5-9V3"/></svg></span>
  <span class="sp-tx"><b>اقفل قائمة الأمراض</b><i>القائمة مفتوحة — اختار المرض اللي تحته</i></span>
  <span class="sp-go" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M14 5l-7 7 7 7"/></svg></span>
 </button>
 <p class="sp-demo">معاينة تصميم — أسماء الأمراض والآفات من قائمة المحصول نفسه، والمستحضرات والمعدلات من توصيات لجنة المبيدات ٢٠٢٦.</p>
 <div class="sp-search"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.6-3.6"/></svg><input id="ct-q" type="search" placeholder="دور باسم المرض أو الحشرة..." aria-label="بحث"></div>
 <p class="sp-hint">العدد: <b id="ct-cnt">%d</b> مدخل</p>
 <div class="ct-rows sp-rows" id="ct-rows">%s</div>
</div>""" % (len(rows), ''.join(rows))

start = h.find('<input class="am-search"')
if start < 0:
    start = h.find('<input class="am-search')
assert start > 0, 'no search input'
last_art = h.rfind('</article>')
end = h.find('</div>', last_art) + len('</div>')
print('replace', start, end, 'len', end - start)
h = h[:start] + '<style id="ct-css">' + css + '</style>' + panel + script + h[end:]
h = h.replace('<p class="def-cnote">','<p class="def-cnote" style="background:#f4f7ee!important;color:#0b2e22!important;border:1px solid #dfe7d6!important;border-radius:14px!important;padding:12px 14px!important;-webkit-text-fill-color:#0b2e22!important">',1)
open(src, 'w', encoding='utf-8').write(h)
print('written', len(h))
