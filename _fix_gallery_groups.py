#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""gallery.html: تحويل صف الأزرار المسطّح لنظام 3 أقسام (خضر/فاكهة/حقلية) زي photos.html."""
import io, re, sys

P = "gallery.html"
t = io.open(P, encoding="utf-8").read()
orig = t

# ---------- 1) CSS ----------
css_anchor = ".gal-chip.on{background:#0b2e22;color:#fff;border-color:#0b2e22}"
assert t.count(css_anchor) == 1, "css anchor"
css_new = css_anchor + """
.gal-chips{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 14px}
.gal-crops{display:none}
.gal-crops.on{display:flex}
.gal-chip i{font-style:normal;font-weight:400;font-size:11px;color:#6b7a72;margin-inline-start:5px}
.gal-chip.on i{color:#cfe3d6}"""
t = t.replace(css_anchor, css_new, 1)

# ---------- 2) markup ----------
m1_old = '  <div style="display:flex;flex-wrap:wrap;gap:8px;margin:0 0 14px" id="g-crops"></div>'
m1_new = ('  <div class="gal-chips" id="g-groups"></div>\n'
          '  <div class="gal-chips gal-crops" id="g-crops"></div>')
assert t.count(m1_old) == 1, "markup g-crops"
t = t.replace(m1_old, m1_new, 1)

m2_old = '  <div style="display:flex;flex-wrap:wrap;gap:8px;margin:0 0 14px" id="pg-crops"></div>'
m2_new = ('  <div class="gal-chips" id="pg-groups"></div>\n'
          '  <div class="gal-chips gal-crops" id="pg-crops"></div>')
assert t.count(m2_old) == 1, "markup pg-crops"
t = t.replace(m2_old, m2_new, 1)

# ---------- 3) JS block 1 ----------
js1_old = """  document.addEventListener('DOMContentLoaded',function(){
    var box=document.getElementById('g-crops');
    box.innerHTML=['الكل'].concat(CROPS).map(function(c){return '<button type="button" class="gal-chip'+(c==='الكل'?' on':'')+'" data-c="'+esc(c)+'">'+esc(c)+'</button>'}).join('');
    box.addEventListener('click',function(e){
      var b=e.target.closest('.gal-chip'); if(!b) return;
      cur=b.getAttribute('data-c');
      Array.prototype.forEach.call(box.children,function(x){x.classList.toggle('on',x===b)});
      render();
    });
    document.getElementById('g-q').addEventListener('input',render);
    render();
  });"""
assert t.count(js1_old) == 1, "js1 anchor"

js1_new = """  var GROUPS={
    veg:{label:'خضر',crops:["الطماطم","البطاطس","الباذنجان","البامية","البسلة","البصل","الثوم","الجزر","الفاصوليا","الفلفل","الفراولة","الكرنب","القرنبيط","البروكلى","الكنتالوب","البطيخ","الشهد","القرع العسلى","البطاطا","كوسة اللب"]},
    fruit:{label:'فاكهة',crops:["الموالح","المانجو","العنب","الموز","النخيل","نخيل السايكس","الجوافة","الرمان","التفاح","الكمثرى","الكمثرى (أشجار الفاكهة)","الخوخ","الزيتون","بطيخ اللب","حدائق الفاكهة"]},
    field:{label:'حقلية',crops:["الذرة الشامية","القمح","الأرز","البرسيم","الفول البلدى","الفول السودانى","فول الصويا","القطن","السمسم","الكتان","الكركديه","اللوبيا","بنجر السكر","قصب السكر","دوار الشمس","المسطحات الخضراء","حشائش (محاصيل متعددة)","محاصيل متنوعة"]}
  };
  var CURG=null;
  function countOf(c){var n=0;for(var i=0;i<CARDS.length;i++){if(CARDS[i].crop===c)n++}return n}
  function groupOf(crop){for(var k in GROUPS){if(GROUPS[k].crops.indexOf(crop)>-1)return k}return null}
  function paintGroups(){
    Array.prototype.forEach.call(document.querySelectorAll('#g-groups .gal-chip'),function(b){b.classList.toggle('on',b.getAttribute('data-g')===CURG)});
  }
  function buildCrops(g){
    var box=document.getElementById('g-crops');
    box.innerHTML=GROUPS[g].crops.map(function(c){
      var n=countOf(c);
      return '<button type="button" class="gal-chip'+(c===cur?' on':'')+'" data-c="'+esc(c)+'">'+esc(c)+(n?'<i>'+n+' صورة</i>':'')+'</button>';
    }).join('');
    box.classList.add('on');
  }
  function openGroup(g,scroll,crop){
    CURG=g; cur=crop||'الكل'; paintGroups(); buildCrops(g); render();
    if(scroll){var el=document.getElementById('g-crops'); if(el){window.scrollTo({top:el.getBoundingClientRect().top+window.pageYOffset-70,behavior:'smooth'})}}
  }
  function shutGroups(){
    CURG=null; cur='الكل'; paintGroups();
    var box=document.getElementById('g-crops'); box.classList.remove('on'); box.innerHTML=''; render();
  }
  function setG(g){try{var u=new URL(location.href); if(g){u.searchParams.set('g',g)}else{u.searchParams.delete('g')} history.replaceState(null,'',u.toString())}catch(e){}}
  document.addEventListener('DOMContentLoaded',function(){
    var gbox=document.getElementById('g-groups');
    gbox.innerHTML=Object.keys(GROUPS).map(function(k){return '<button type="button" class="gal-chip" data-g="'+k+'">'+esc(GROUPS[k].label)+'</button>'}).join('');
    gbox.addEventListener('click',function(e){
      var b=e.target.closest('.gal-chip'); if(!b) return;
      var g=b.getAttribute('data-g');
      if(CURG===g){shutGroups(); setG(null)} else {openGroup(g,true); setG(g)}
    });
    document.getElementById('g-crops').addEventListener('click',function(e){
      var b=e.target.closest('.gal-chip'); if(!b) return;
      cur=b.getAttribute('data-c');
      Array.prototype.forEach.call(this.children,function(x){x.classList.toggle('on',x===b)});
      setG(cur); render();
    });
    document.getElementById('g-q').addEventListener('input',render);
    var q={};
    (location.search||'').replace(/^\\?/,'').split('&').forEach(function(kv){if(!kv)return;var a=kv.split('=');q[decodeURIComponent(a[0])]=decodeURIComponent((a[1]||'').replace(/\\+/g,' '))});
    var gv=q.g;
    if(gv){
      if(GROUPS[gv]){openGroup(gv,false)}
      else{var k2=groupOf(gv); if(k2){openGroup(k2,false,gv)}}
    }
    render();
  });"""
t = t.replace(js1_old, js1_new, 1)

# ---------- 4) JS block 2 ----------
js2_old = """  document.addEventListener('DOMContentLoaded',function(){
    var box=document.getElementById('pg-crops');
    box.innerHTML=['الكل'].concat(CROPS).map(function(c){return '<button type="button" class="gal-chip'+(c==='الكل'?' on':'')+'" data-c="'+esc(c)+'">'+esc(c)+'</button>'}).join('');
    box.addEventListener('click',function(e){
      var b=e.target.closest('.gal-chip'); if(!b) return;
      cur=b.getAttribute('data-c');
      Array.prototype.forEach.call(box.children,function(x){x.classList.toggle('on',x===b)});
      render();
    });
    render();
  });"""
assert t.count(js2_old) == 1, "js2 anchor"

js2_new = """  var GROUPS={
    veg:{label:'خضر',crops:["الطماطم","البطاطس","البسلة","البطيخ","الثوم","الفاصوليا","الفراولة","الفلفل","الكرنب","الكنتالوب"]},
    fruit:{label:'فاكهة',crops:["التفاح","الجوافة","العنب","المانجو","الموالح"]},
    field:{label:'حقلية',crops:["الذرة الشامية","القمح","البنجر","الفول البلدي","القطن","قصب السكر"]}
  };
  var CURG=null;
  function countOf(c){var n=0;for(var i=0;i<ITEMS.length;i++){if(ITEMS[i].crop===c)n++}return n}
  function groupOf(crop){for(var k in GROUPS){if(GROUPS[k].crops.indexOf(crop)>-1)return k}return null}
  function paintGroups(){
    Array.prototype.forEach.call(document.querySelectorAll('#pg-groups .gal-chip'),function(b){b.classList.toggle('on',b.getAttribute('data-g')===CURG)});
  }
  function buildCrops(g){
    var box=document.getElementById('pg-crops');
    box.innerHTML=GROUPS[g].crops.map(function(c){
      var n=countOf(c);
      return '<button type="button" class="gal-chip'+(c===cur?' on':'')+'" data-c="'+esc(c)+'">'+esc(c)+(n?'<i>'+n+' صورة</i>':'')+'</button>';
    }).join('');
    box.classList.add('on');
  }
  function openGroup(g,scroll,crop){
    CURG=g; cur=crop||'الكل'; paintGroups(); buildCrops(g); render();
    if(scroll){var el=document.getElementById('pg-crops'); if(el){window.scrollTo({top:el.getBoundingClientRect().top+window.pageYOffset-70,behavior:'smooth'})}}
  }
  function shutGroups(){
    CURG=null; cur='الكل'; paintGroups();
    var box=document.getElementById('pg-crops'); box.classList.remove('on'); box.innerHTML=''; render();
  }
  function setG(g){try{var u=new URL(location.href); if(g){u.searchParams.set('g',g)}else{u.searchParams.delete('g')} history.replaceState(null,'',u.toString())}catch(e){}}
  document.addEventListener('DOMContentLoaded',function(){
    var gbox=document.getElementById('pg-groups');
    gbox.innerHTML=Object.keys(GROUPS).map(function(k){return '<button type="button" class="gal-chip" data-g="'+k+'">'+esc(GROUPS[k].label)+'</button>'}).join('');
    gbox.addEventListener('click',function(e){
      var b=e.target.closest('.gal-chip'); if(!b) return;
      var g=b.getAttribute('data-g');
      if(CURG===g){shutGroups(); setG(null)} else {openGroup(g,true); setG(g)}
    });
    document.getElementById('pg-crops').addEventListener('click',function(e){
      var b=e.target.closest('.gal-chip'); if(!b) return;
      cur=b.getAttribute('data-c');
      Array.prototype.forEach.call(this.children,function(x){x.classList.toggle('on',x===b)});
      setG(cur); render();
    });
    var q={};
    (location.search||'').replace(/^\\?/,'').split('&').forEach(function(kv){if(!kv)return;var a=kv.split('=');q[decodeURIComponent(a[0])]=decodeURIComponent((a[1]||'').replace(/\\+/g,' '))});
    var gv=q.g;
    if(gv){
      if(GROUPS[gv]){openGroup(gv,false)}
      else{var k2=groupOf(gv); if(k2){openGroup(k2,false,gv)}}
    }
    render();
  });"""
t = t.replace(js2_old, js2_new, 1)

io.open(P, "w", encoding="utf-8").write(t)
print("gallery.html updated; bytes", len(orig), "->", len(t))
