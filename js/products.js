/* دليل المستحضرات: بحث بالاسم التجاري أو المادة الفعالة أو المحصول + كارت لكل مستحضر */
(function(){
  var elQ=document.getElementById('pr-q'), elSt=document.getElementById('pr-status'),
      elRes=document.getElementById('pr-results'), elCl=document.getElementById('pr-clear'),
      elCrops=document.getElementById('pr-crops');
  if(!elQ||!elRes) return;
  var AS=window.AgroSearch||{norm:function(s){return (s||'').toLowerCase()}};
  var all=[], meta=null, cropFilter='', openId='', LIMIT=40;

  function esc(s){ return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]}) }
  function norm(s){ return AS.norm(s||'') }
  function squash(s){ return norm(s).replace(/[\s\-\/\.\,\%\(\)\[\]]+/g,'') }

  /* فهرس البحث: اسم تجاري + مادة فعالة (عربي/إنجليزي) + محصول + آفة/مرض + معدل + أي أعمدة زيادة (رقم تسجيل، شركة، مجموعة) */
  function hay(p){
    if(p.__hay) return p.__hay;
    var h=[norm(p.trade), squash(p.trade), norm(p.active), squash(p.active), norm(p.active_ar), squash(p.active_ar)];
    (p.crop_names||[]).forEach(function(c){ h.push(norm(c)); h.push(squash(c)); });
    (p.crops||[]).forEach(function(c){
      if(c.pest){ h.push(norm(c.pest)); h.push(squash(c.pest)); }
      if(c.rate){ h.push(norm(c.rate)); h.push(squash(c.rate)); }
    });
    if(p.form){ h.push(norm(p.form)); }
    if(p.x){ Object.keys(p.x).forEach(function(k){ var v=p.x[k]; if(v){ h.push(norm(v)); h.push(squash(v)); } }); }
    p.__hay=h; return h;
  }
  /* بيشيل "ال" من أول الكلمات عشان «ذبابة بيضاء» تلاقي «الذبابة البيضاء» */
  function delAl(s){ return String(s||'').replace(/(^|\s)ال/g,'$1'); }
  function score(p, t, ts, toks){
    var h=hay(p), best=99;
    var ta=delAl(t), tsa=delAl(ts);
    for(var i=0;i<h.length;i++){
      var x=h[i];
      if(!x) continue;
      var xa=delAl(x);
      if(x===t||x===ts||xa===ta||xa===tsa) return 0;
      if(x.indexOf(t)===0||(ts.length>1&&x.indexOf(ts)===0)||xa.indexOf(ta)===0||(tsa.length>1&&xa.indexOf(tsa)===0)){ if(best>1) best=1; }
      else if(x.indexOf(t)>-1||(ts.length>1&&x.indexOf(ts)>-1)||xa.indexOf(ta)>-1||(tsa.length>1&&xa.indexOf(tsa)>-1)){ if(best>2) best=2; }
    }
    if(best===99 && toks.length){
      var one=h.some(function(x){ var xa=delAl(x); return toks.every(function(w){ return xa.indexOf(w)>-1 }); });
      if(one) best=3;
      else if(toks.every(function(w){ return h.some(function(x){ return delAl(x).indexOf(w)>-1 }) })) best=4;
    }
    return best;
  }

  function cropRow(c){
    var href=c.crop_key ? 'crop.html?c='+encodeURIComponent(c.crop_key) : '';
    var src=c.file ? '<a class="prod-src" href="pdf/'+encodeURIComponent(c.file)+(c.pdf_page?'#page='+c.pdf_page:'')+'" target="_blank" rel="noopener">من الجدول — صفحة '+esc(c.pdf_page||c.page||'')+'</a>' : '<span class="prod-src">الكتاب — صفحة '+esc(c.page||'—')+'</span>';
    return '<div class="act-row" style="align-items:flex-start">'
      + '<div class="act-main"><b>'+(href?'<a href="'+href+'">'+esc(c.crop)+'</a>':esc(c.crop))+'</b>'
      + '<span class="act-meta">'+esc(c.pest||'')+'</span></div>'
      + '<div class="act-nums"><span>'+esc(c.rate||'—')+'</span><span>أمان '+(c.phi?c.phi+' يوم':'—')+'</span>'+src+'</div>'
      + '</div>';
  }
  function card(p){
    var open = p.id===openId;
    var brief=[p.active_ar, p.active].filter(Boolean).join(' — ');
    var crops=p.crops||[];
    var uniqCrops=(p.crop_names||[]).slice();
    return '<div class="prod acc'+(open?' is-open':'')+'" id="'+esc(p.id)+'" data-id="'+esc(p.id)+'" role="button" tabindex="0" aria-expanded="'+(open?'true':'false')+'">'
      + '<div class="acc-head"><div class="prod-top"><b>'+esc(p.trade)+'</b>'
      + '<span class="prod-use">'+esc(p.form||'')+(p.form?' · ':'')+uniqCrops.length+' محصول</span></div>'
      + '<span class="acc-caret" aria-hidden="true">'+(open?'−':'+')+'</span></div>'
      + '<div class="acc-brief">'+esc(brief)+'</div>'
      + (function(){
          var rates={}, seen=[];
          crops.forEach(function(c){ if(c.rate && !rates[c.rate]){ rates[c.rate]=1; seen.push(c.rate); } });
          var extra=[];
          if(p.x){
            if(p.x.reg_no) extra.push('تسجيل: '+p.x.reg_no);
            if(p.x.company) extra.push('الشركة: '+p.x.company);
            if(p.x.group) extra.push('المجموعة: '+p.x.group);
          }
          var line=seen.length?('<span class="acc-rates">المعدل: '+esc(seen.slice(0,3).join(' / '))+(seen.length>3?' …':'')+'</span>'):'';
          var ex=extra.length?('<span class="acc-rates">'+esc(extra.join(' · '))+'</span>'):'';
          return line+ex;
        })()
      + '<div class="acc-panel"'+(open?'':' hidden')+'>'
      + '<div class="prod-active">'+esc(uniqCrops.join(' · '))+'</div>'
      + (crops.length?crops.map(cropRow).join(''):'')
      + '</div></div>';
  }

  function renderCrops(){
    if(!elCrops) return;
    var counts={}, names={};
    all.forEach(function(p){ (p.crops||[]).forEach(function(c){ counts[c.crop]=(counts[c.crop]||0)+1; names[c.crop]=c.crop_key||''; }); });
    var list=Object.keys(counts).sort(function(a,b){ return counts[b]-counts[a] });
    var html='<a href="#" data-crop="" class="'+(cropFilter?'':'active')+'">كل المحاصيل <span style="opacity:.7">('+all.length+')</span></a>';
    list.slice(0,24).forEach(function(c){
      html+='<a href="#" data-crop="'+esc(c)+'" class="'+(cropFilter===c?'active':'')+'">'+esc(c)+' <span style="opacity:.7">('+counts[c]+')</span></a>';
    });
    elCrops.innerHTML=html;
    elCrops.querySelectorAll('a').forEach(function(a){
      a.addEventListener('click',function(e){ e.preventDefault(); cropFilter=a.getAttribute('data-crop')||''; openId=''; renderCrops(); run(); });
    });
  }

  function run(){
    var t=norm(elQ.value.trim()), ts=squash(elQ.value.trim());
    var toks=t.split(/\s+/).map(function(w){return w.replace(/^ال/,'')}).filter(function(w){return w.length>=2});
    elCl.hidden=!elQ.value.trim();
    var list=all;
    if(cropFilter) list=list.filter(function(p){ return (p.crop_names||[]).indexOf(cropFilter)>-1 });
    var scored=[];
    if(t.length>=2){
      list.forEach(function(p){ var s=score(p,t,ts,toks); if(s<99) scored.push({p:p,s:s}); });
      scored.sort(function(a,b){ return a.s-b.s || b.p.n_crops-a.p.n_crops || (a.p.trade<b.p.trade?-1:1) });
      list=scored.map(function(x){ return x.p });
    } else {
      list=list.slice().sort(function(a,b){ return b.n_crops-a.n_crops || (a.trade<b.trade?-1:1) });
    }
    var shown=list.slice(0,LIMIT);
    elRes.innerHTML = shown.length
      ? '<div class="rate-head"><h3>'+(t.length>=2?'نتايج البحث':'أكتر المستحضرات تسجيلًا على محاصيل')+'</h3><span>'+list.length+' مستحضر</span></div>'
        + '<div class="prod-grid">'+shown.map(card).join('')+'</div>'
        + (list.length>shown.length?'<p class="h-more">بتشوف أول '+shown.length+' من '+list.length+' — حدّد البحث أو اختار محصول.</p>':'')
      : '<p class="calc-out">مفيش مستحضر مطابق. جرّب جزء من الاسم التجاري أو المادة الفعالة، أو اختار محصول من فوق.</p>';
    elSt.textContent = t.length>=2 || cropFilter
      ? (list.length+' مستحضر'+(cropFilter?' على '+cropFilter:''))
      : ('المستحضرات: '+all.length+' — ابحث أو اختار محصول.');
    bindCards();
    if(openId){ var el=document.getElementById(openId); if(el) el.scrollIntoView({block:'center'}); }
  }

  function toggle(cardEl){
    var id=cardEl.getAttribute('data-id');
    var panel=cardEl.querySelector('.acc-panel');
    var caret=cardEl.querySelector('.acc-caret');
    var isOpen=!panel.hidden;
    panel.hidden=isOpen;
    cardEl.classList.toggle('is-open',!isOpen);
    cardEl.setAttribute('aria-expanded',isOpen?'false':'true');
    if(caret) caret.textContent=isOpen?'+':'−';
    openId=isOpen?'':id;
  }
  function bindCards(){
    elRes.querySelectorAll('.prod.acc').forEach(function(c){
      c.addEventListener('click',function(e){
        if(e.target.closest('a')) return;
        toggle(c);
      });
      c.addEventListener('keydown',function(e){ if(e.key==='Enter'||e.key===' '){ e.preventDefault(); toggle(c); } });
    });
  }

  var timer=null;
  elQ.addEventListener('input',function(){ clearTimeout(timer); timer=setTimeout(function(){ openId=''; run(); },120); });
  elQ.addEventListener('keydown',function(e){ if(e.key==='Escape'){ elQ.value=''; run(); } });
  elCl.addEventListener('click',function(){ elQ.value=''; run(); elQ.focus(); });

  fetch('data/products.json?v=193').then(function(r){ return r.json() }).then(function(d){
    meta=d.meta||{}; all=d.products||[];
    var qs=new URLSearchParams(location.search);
    var pre=qs.get('t')||qs.get('q')||qs.get('a')||'';
    var crop=qs.get('crop')||'';
    if(crop){ var hit=all.find(function(p){ return (p.crops||[]).some(function(c){ return c.crop_key===crop }) }); if(hit){ cropFilter=hit.crops.find(function(c){ return c.crop_key===crop }).crop; } }
    if(qs.get('p')) openId=qs.get('p');
    if(pre) elQ.value=pre;
    renderCrops(); run();
  }).catch(function(){ elSt.textContent='مش قادر أحمّل بيانات المستحضرات. جرّب تحديث الصفحة.'; });
})();
