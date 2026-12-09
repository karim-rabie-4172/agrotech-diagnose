/* فهرس بيانات الموقع التوصيات 2026: بحث بالمادة الفعالة والاسم التجاري والمحصول والآفة/المرض والمعدل ورقم التسجيل */
(function(){
  var elQ=document.getElementById('bk-q'), elSt=document.getElementById('bk-status'),
      elRes=document.getElementById('bk-results'), elCl=document.getElementById('bk-clear'),
      elCrops=document.getElementById('bk-crops'), elTypes=document.getElementById('bk-types'),
      elSecs=document.getElementById('bk-sections'), elChap=document.getElementById('bk-chap'),
      elConf=document.getElementById('bk-conf');
  if(!elQ||!elRes) return;
  var AS=window.AgroSearch||{norm:function(s){return (s||'').toLowerCase()}};
  function esc(s){ return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]}) }
  function norm(s){ return AS.norm(s||'') }
  function delAl(s){ return String(s||'').replace(/(^|\s)ال/g,'$1'); }
  var rows=[], meta=null, cropFilter='', typeFilter='', secFilter='', chapFilter='', confOnly=false, LIMIT=60;

  function hayRow(r){
    if(r.__h) return r.__h;
    var h=[r.trade,r.active,r.active_ar,r.crop,r.pest,r.pest_type,r.rate,r.reg_no,r.form,r.conc,r.who];
    if(window.AgroGroups){ (AgroGroups.forActive(r.active)||[]).forEach(function(g){ h.push(g.committee+' '+g.code) }) }
    r.__h=h.filter(Boolean).map(function(x){ return norm(x) });
    return r.__h;
  }
  function match(r,t,toks){
    var h=hayRow(r), ta=delAl(t);
    for(var i=0;i<h.length;i++){
      var x=h[i], xa=delAl(x);
      if(x===t||xa===ta) return 0;
      if(x.indexOf(t)===0||xa.indexOf(ta)===0) return 1;
      if(x.indexOf(t)>-1||xa.indexOf(ta)>-1) return 2;
    }
    if(toks.length && h.some(function(x){ var xa=delAl(x); return toks.every(function(w){ return xa.indexOf(w)>-1 }) })) return 3;
    if(toks.length && toks.every(function(w){ return h.some(function(x){ return delAl(x).indexOf(w)>-1 }) })) return 4;
    return 99;
  }

  function confTag(c){
    if(c==='low') return '<span class="conf conf-low">⚠ محتاج مراجعة</span>';
    if(c==='medium') return '<span class="conf conf-med">⚠ راجعه</span>';
    return '';
  }
  function card(r){
    var crop = r.crop_key ? '<a href="crop.html?c='+encodeURIComponent(r.crop_key)+'">'+esc(r.crop)+'</a>' : esc(r.crop||'—');
    return '<div class="bk-row">'
      + '<div class="bk-top"><b>'+esc(r.trade||'—')+'</b><span class="yr yr26">٢٠٢٦</span>'
      + '<span class="bk-ai">'+esc(r.active||'—')+(r.conc?' '+esc(r.conc):'')+(r.form?' '+esc(r.form):'')+'</span></div>'
      + (r.active_ar?'<div class="acc-brief">'+esc(r.active_ar)+'</div>':'')
      + '<div class="bk-use">'+crop+' — '+esc(r.pest||'—')+(r.pest_type?' <span class="bk-type">'+esc(r.pest_type)+'</span>':'')+'</div>'
      + '<div class="bk-nums"><span>المعدل: '+esc(r.rate||'—')+'</span><span>أمان '+(r.phi!=null?r.phi+' يوم':'—')+'</span>'
      + '<span>تسجيل '+(r.reg_no?esc(r.reg_no):'—')+'</span><span>WHO '+(r.who?esc(r.who):'—')+'</span>'
      + '<span style="color:#8a978c">حالة التسجيل: مش متوفرة في البيانات</span>'
      + '<span class="prod-src">ص '+esc(r.page||'—')+'</span>'
      + '<span class="bk-grp">'+(window.AgroGroups?AgroGroups.html(r.active,[r.pest_type]):'—')+'</span>'+confTag(r.conf)+'</div>'
      + '</div>';
  }

  function chip(container, items, current, cb){
    if(!container) return;
    var html='<a href="#" data-v="" class="'+(current?'':'active')+'">الكل</a>';
    items.forEach(function(it){
      html+='<a href="#" data-v="'+esc(it.v)+'" class="'+(current===it.v?'active':'')+'">'+esc(it.n)+(it.c!=null?' <span style="opacity:.7">('+it.c+')</span>':'')+'</a>';
    });
    container.innerHTML=html;
    container.querySelectorAll('a').forEach(function(a){
      a.addEventListener('click',function(e){ e.preventDefault(); cb(a.getAttribute('data-v')||''); });
    });
  }

  var CHAPS=[{v:'insects_diseases',n:'حشرات وأمراض'},{v:'herbicides',n:'حشائش'}];
  var crops=[], types=[];

  function bindFilters(){
    chip(elCrops, crops, cropFilter, function(v){ cropFilter=v; bindFilters(); run(); });
    chip(elTypes, types, typeFilter, function(v){ typeFilter=v; bindFilters(); run(); });
    chip(elChap, CHAPS, chapFilter, function(v){ chapFilter=v; bindFilters(); run(); });
    chip(elConf, [{v:'flag',n:'محتاج مراجعة'}], confOnly?'flag':'', function(v){ confOnly=(v==='flag'); bindFilters(); run(); });
  }

  function run(){
    var t=norm(elQ.value.trim());
    var toks=t.split(/\s+/).map(function(w){return w.replace(/^ال/,'')}).filter(function(w){return w.length>=2});
    elCl.hidden=!elQ.value.trim();
    var list=rows.filter(function(r){
      if(cropFilter && r.crop!==cropFilter) return false;
      if(typeFilter && r.pest_type!==typeFilter) return false;
      if(secFilter && r.section!==secFilter) return false;
      if(chapFilter && r.chapter!==chapFilter) return false;
      if(confOnly && r.conf==='high') return false;
      return true;
    });
    if(t.length>=2){
      var sc=[];
      list.forEach(function(r){ var s=match(r,t,toks); if(s<99) sc.push({r:r,s:s}); });
      sc.sort(function(a,b){ return a.s-b.s || (a.r.page||0)-(b.r.page||0) });
      list=sc.map(function(x){ return x.r });
    }
    var shown=list.slice(0,LIMIT);
    if(!shown.length){
      elRes.innerHTML='<p class="calc-out">مفيش صف مطابق. جرّب اسم تجاري أو مادة فعالة أو آفة.</p>';
      elSt.textContent='0 صف';
      return;
    }
    if(t.length<2 && !typeFilter){
      var ORDER=['حشرات','فطريات','حشائش','أكاروسات','نيماتودا',''];
      var byType={};
      list.forEach(function(r){ var k=r.pest_type||''; (byType[k]=byType[k]||[]).push(r); });
      var keys=Object.keys(byType).sort(function(a,b){
        var ia=ORDER.indexOf(a), ib=ORDER.indexOf(b); if(ia<0) ia=90; if(ib<0) ib=90;
        return ia-ib || byType[b].length-byType[a].length;
      });
      var html='<div class="rate-head"><h3>صفوف البيانات</h3><span>'+list.length+' صف</span></div>';
      keys.forEach(function(k,i){
        var g=byType[k], gs=g.slice(0,LIMIT), nm=k||'بدون نوع آفة';
        html+='<div class="group-head acc-toggle bk-acc"><h3>'+esc(nm)+'</h3><span class="group-count">'+g.length+' صف</span>'
          + '<button type="button" class="acc-hit" aria-expanded="false" aria-controls="bk-acc-'+i+'" aria-label="افتح أو اقفل '+esc(nm)+'"><span class="acc-arrow" aria-hidden="true"></span></button></div>'
          + '<div class="acc-panel" id="bk-acc-'+i+'"><div class="acc-inner"><div class="bk-grid">'+gs.map(card).join('')+'</div>'
          + (g.length>gs.length?'<p class="h-more">بيظهر أول '+gs.length+' من '+g.length+' — ضيّق البحث أو اختار محصول.</p>':'')
          + '</div></div>';
      });
      elRes.innerHTML=html;
      elRes.querySelectorAll('.bk-acc .acc-hit').forEach(function(btn){
        btn.addEventListener('click',function(){
          var open=btn.getAttribute('aria-expanded')==='true';
          btn.setAttribute('aria-expanded',open?'false':'true');
          var pnl=document.getElementById(btn.getAttribute('aria-controls'));
          if(pnl) pnl.classList.toggle('open',!open);
        });
      });
    } else {
      elRes.innerHTML='<div class="rate-head"><h3>'+(t.length>=2?'نتايج البحث':'صفوف البيانات')+'</h3><span>'+list.length+' صف</span></div>'
        + '<div class="bk-grid">'+shown.map(card).join('')+'</div>'
        + (list.length>shown.length?'<p class="h-more">بيظهر أول '+shown.length+' من '+list.length+' — ضيّق البحث أو اختار محصول/نوع آفة.</p>':'');
    }
    elSt.textContent=list.length+' صف';
  }

  fetch('data/book2026.json?v=492').then(function(r){ return r.json() }).then(function(d){
    meta=d.meta||{};
    rows=[];
    (d.products||[]).forEach(function(p){
      (p.crops||[]).forEach(function(c){
        rows.push({trade:p.trade, active:p.active, active_ar:p.active_ar, conc:p.conc, form:p.form,
          crop:c.crop, crop_key:c.crop_key, section:c.section, pest:c.pest, pest_type:c.pest_type,
          chapter:c.chapter, rate:c.rate, phi:c.phi, reg_no:c.reg_no, who:c.who, page:c.page, conf:c.conf});
      });
    });
    var cnt={}, tcnt={};
    rows.forEach(function(r){ if(r.crop) cnt[r.crop]=(cnt[r.crop]||0)+1; if(r.pest_type) tcnt[r.pest_type]=(tcnt[r.pest_type]||0)+1; });
    crops=Object.keys(cnt).sort(function(a,b){ return cnt[b]-cnt[a] }).map(function(c){ return {v:c,n:c,c:cnt[c]} });
    types=Object.keys(tcnt).sort(function(a,b){ return tcnt[b]-tcnt[a] }).map(function(c){ return {v:c,n:c,c:tcnt[c]} });
    bindFilters();
    if(elSecs && meta.sections){
      elSecs.innerHTML=meta.sections.map(function(s){
        return '<a href="#" data-k="'+esc(s.key)+'" class="bk-sec'+(secFilter===s.key?' active':'')+'"><b>'+esc(s.name)+'</b><span>'+s.rows+' صف</span></a>';
      }).join('');
      elSecs.querySelectorAll('a').forEach(function(a){
        a.addEventListener('click',function(e){
          e.preventDefault();
          secFilter = secFilter===a.getAttribute('data-k') ? '' : a.getAttribute('data-k');
          elSecs.querySelectorAll('a').forEach(function(x){ x.classList.toggle('active', x.getAttribute('data-k')===secFilter) });
          run();
        });
      });
    }
    var qs=new URLSearchParams(location.search);
    var pre=qs.get('q')||qs.get('t')||'';
    if(pre) elQ.value=pre;
    if(qs.get('crop')) cropFilter=qs.get('crop');
    if(qs.get('sec')) secFilter=qs.get('sec');
    if(pre||qs.get('crop')||qs.get('sec')) bindFilters();
    run();
    /* بعد تحميل خريطة المجموعات نعيد الرسم عشان الكود يظهر */
    if(window.AgroGroups){ AgroGroups.load().then(function(){ rows.forEach(function(r){ r.__h=null }); run(); }); }
  }).catch(function(){ elSt.textContent='مش قادر أحمّل فهرس ٢٠٢٦. جرّب تحديث الصفحة.'; });

  var timer=null;
  elQ.addEventListener('input',function(){ clearTimeout(timer); timer=setTimeout(run,120); });
  elQ.addEventListener('keydown',function(e){ if(e.key==='Escape'){ elQ.value=''; run(); } });
  elCl.addEventListener('click',function(){ elQ.value=''; run(); elQ.focus(); });
})();
