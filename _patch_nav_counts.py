# -*- coding: utf-8 -*-
"""بلوك «اختار القسم» يقرأ أعداد الكروت من data/amrad/index.json (مصدر الحقيقة) بدل amrad-nav.json."""
import io

P = 'amrad.html'
h = io.open(P, encoding='utf-8').read()

OLD = "  fetch('data/amrad-nav.json?v=1').then(function(r){return r.json();}).then(function(d){DATA=d;render();})\n    .catch(function(){box.innerHTML='<p class=\"nv-note\">تعذّر تحميل بيانات التنقّل.</p>';});"

NEW = """  function nrm(s){return String(s||'').replace(/[\\u064B-\\u0652\\u0640]/g,'').replace(/[\\u0623\\u0625\\u0622]/g,'\\u0627').replace(/\\u0649/g,'\\u064A').replace(/\\u0629/g,'\\u0647').replace(/\\s+/g,' ').trim();}
  Promise.all([
    fetch('data/amrad-nav.json?v=2').then(function(r){return r.json();}),
    fetch('data/amrad/index.json?v=2',{cache:'force-cache'}).then(function(r){return r.json();}).catch(function(){return {crops:[]};})
  ]).then(function(res){
    var d=res[0]||{}, idx=res[1]||{}, map={};
    (idx.crops||[]).forEach(function(c){map[nrm(c.ar)]=c.n;});
    (d.groups||[]).forEach(function(g){
      (g.crops||[]).forEach(function(cr){
        var n=map[nrm(cr.ar)];
        if(typeof n==='number') cr.n=n;
      });
    });
    DATA=d;render();
  })
    .catch(function(){box.innerHTML='<p class="nv-note">تعذّر تحميل بيانات التنقّل.</p>';});"""

assert OLD in h, 'fetch block not found'
h = h.replace(OLD, NEW, 1)
io.open(P, 'w', encoding='utf-8').write(h)
print('nav block now reads index.json')
