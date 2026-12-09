/* دليل المستحضرات: بحث بالاسم التجاري أو المادة الفعالة أو المحصول أو المرض/الآفة أو المعدل.
   طبقتين: 2025 (data/products.json) و2026 (data/book2026.json) — كل واحدة منفصلة، والمستخدم يختار. */
(function(){
  var elQ=document.getElementById('pr-q'), elSt=document.getElementById('pr-status'),
      elRes=document.getElementById('pr-results'), elCl=document.getElementById('pr-clear'),
      elCrops=document.getElementById('pr-crops'), elLayers=document.getElementById('pr-layers');
  if(!elQ||!elRes) return;
  var AS=window.AgroSearch||{norm:function(s){return (s||'').toLowerCase()}};
  var base=[], b26=[], all=[], meta=null, meta26=null, SECNAME={};
  var layer='both', cropFilter='', openId='', LIMIT=40, loading26=false, b26ready=false;

  function esc(s){ return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]}) }
  function norm(s){ return AS.norm(s||'') }
  function squash(s){ return norm(s).replace(/[\s\-\/\.\,\%\(\)\[\]]+/g,'') }

  /* فهرس البحث: اسم تجاري + مادة فعالة (عربي/إنجليزي) + محصول + آفة/مرض + معدل + رقم تسجيل + تصنيف + نوع الآفة */
  function hay(p){
    if(p.__hay) return p.__hay;
    var h=[norm(p.trade), squash(p.trade), norm(p.active), squash(p.active), norm(p.active_ar), squash(p.active_ar)];
    (p.crop_names||[]).forEach(function(c){ h.push(norm(c)); h.push(squash(c)); });
    (p.crops||[]).forEach(function(c){
      if(c.pest){ h.push(norm(c.pest)); h.push(squash(c.pest)); }
      if(c.rate){ h.push(norm(c.rate)); h.push(squash(c.rate)); }
      if(c.reg_no){ h.push(norm(c.reg_no)); }
      if(c.pest_type){ h.push(norm(c.pest_type)); }
      if(c.section && SECNAME[c.section]){ h.push(norm(SECNAME[c.section])); }
    });
    if(p.form){ h.push(norm(p.form)); }
    if(p.conc){ h.push(norm(p.conc)); }
    if(p.reg_no){ h.push(norm(p.reg_no)); }
    if(p.who){ h.push(norm(p.who)); }
    (p.pest_types||[]).forEach(function(t){ h.push(norm(t)); });
    if(p.x){ Object.keys(p.x).forEach(function(k){ var v=p.x[k]; if(v){ h.push(norm(v)); h.push(squash(v)); } }); }
    (ARI[norm(p.active)]||[]).forEach(function(a){ h.push(norm(a)); h.push(squash(a)); });
    var GG=(window.AgroGroups&&AgroGroups.forActive)?AgroGroups.forActive(p.active):[];
    GG.forEach(function(g){ h.push(norm(g.committee+' '+g.code)); h.push(squash(g.committee+g.code)); });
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

  function confTag(c){
    if(c==='low') return '<span class="conf conf-low">⚠ محتاج مراجعة</span>';
    if(c==='medium') return '<span class="conf conf-med">⚠ راجعه</span>';
    return '';
  }
  function cropRow(c){
    if(c.chapter){ /* صف من كتاب ٢٠٢٦ */
      var sec=c.section&&SECNAME[c.section] ? ' · '+esc(SECNAME[c.section]) : '';
      return '<div class="act-row" style="align-items:flex-start">'
        + '<div class="act-main"><b>'+esc(c.crop||'—')+'</b>'
        + '<span class="act-meta">'+esc(c.pest||'—')+(c.pest_type?' · '+esc(c.pest_type):'')+sec+'</span></div>'
        + '<div class="act-nums"><span>'+esc(c.rate||'—')+'</span>'
        + '<span>أمان '+(c.phi!=null?c.phi+' يوم':'—')+'</span>'
        + '<span>تسجيل '+(c.reg_no?esc(c.reg_no):'—')+'</span>'
        + '<span>WHO '+(c.who?esc(c.who):'—')+'</span>'
        + '<span class="prod-src">الكتاب ٢٠٢٦ — صفحة '+esc(c.page||'—')+'</span>'
        + confTag(c.conf)+'</div></div>';
    }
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
    var arName=p.active_ar||(ARI[norm(p.active)]||[])[0]||'';
    var brief=[(arName||'—'), p.active].filter(Boolean).join(' — ');
    var briefHtml=arName
      ? '<span class="p-act-ar">'+esc(arName)+'</span><span class="p-act-en">'+esc(p.active||'')+'</span>'
      : '<span class="p-act-en only">'+esc(p.active||'—')+'</span>';
    var crops=p.crops||[];
    var uniqCrops=(p.crop_names||[]).slice();
    var yrTag = p.yr===2026 ? '<span class="yr yr26">٢٠٢٦</span>' : '<span class="yr yr25">٢٠٢٥</span>';
    var rates={}, seen=[];
    crops.forEach(function(c){
      if(!c.rate) return;
      var k=squash(c.rate);
      if(!rates[k]){ rates[k]=1; seen.push(c.rate); }
    });
    var extra=[];
    var reg=p.reg_no||'', who=p.who||'';
    if(!reg){ for(var i=0;i<crops.length;i++){ if(crops[i].reg_no){ reg=crops[i].reg_no; break; } } }
    if(!who){ for(var j=0;j<crops.length;j++){ if(crops[j].who){ who=crops[j].who; break; } } }
    if(reg) extra.push('تسجيل: '+reg);
    if(who) extra.push('WHO: '+who);
    if(p.form||p.conc) extra.push((p.form||'')+(p.conc?' '+p.conc:''));
    if(window.AgroGroups) extra.push('المجموعة: '+AgroGroups.label(p.active, p.pest_types||[]));
    if(p.x){ if(p.x.company) extra.push('الشركة: '+p.x.company); if(p.x.group) extra.push('المجموعة: '+p.x.group); }
    var UNC=window.AGRO_RATE_UNCLEAR||{};
    var unclear=false, shown=[];
    seen.forEach(function(r){
      if(UNC[(p.trade||'')+'||'+String(r).trim()]===1){ unclear=true; }
      else { shown.push(r); }
    });
    var line=shown.length?('<span class="acc-rates">المعدل: '+esc(shown.slice(0,3).join(' / '))+(shown.length>3?' …':'')+'</span>'):'';
    if(unclear) line+='<span class="rate-uncertain">⚠ المعدل غير واضح في المصدر — راجع العبوة</span>';
    var ex=extra.length?('<span class="acc-extra">'+esc(extra.join(' · '))+'</span>'):'';
    return '<div class="prod acc'+(open?' is-open':'')+'" id="'+esc(p.id)+'" data-id="'+esc(p.id)+'" role="button" tabindex="0" aria-expanded="'+(open?'true':'false')+'">'
      + '<div class="acc-head"><div class="prod-top"><b>'+esc(p.trade)+'</b>'+yrTag
      + '<span class="prod-use">'+(p.form?esc(p.form)+' · ':'')+uniqCrops.length+' محصول</span></div>'
      + '<span class="acc-caret" aria-hidden="true">'+(open?'−':'+')+'</span></div>'
      + '<div class="acc-brief">'+briefHtml+'</div>'
      + line + ex
      + (p.conf&&p.conf!=='high'?'<div class="acc-brief">'+confTag(p.conf)+'</div>':'')
      + '<div class="acc-panel"'+(open?'':' hidden')+'>'
      + '<div class="prod-active">'+esc(uniqCrops.join(' · '))+'</div>'
      + (crops.length?crops.map(cropRow).join(''):'')
      + '</div></div>';
  }

  var SECMAP={}, secFilter='';
  function renderCrops(){
    if(!elCrops) return;
    var counts={}, keys={};
    all.forEach(function(p){ (p.crops||[]).forEach(function(c){ if(!c.crop) return; counts[c.crop]=(counts[c.crop]||0)+1; if(c.crop_key) keys[c.crop]=c.crop_key; }) });
    var list=Object.keys(counts).sort(function(a,b){ return counts[b]-counts[a] });
    var shown=secFilter ? list.filter(function(c){ return SECMAP[norm(c)]===secFilter; }) : list.slice(0,28);
    var secs=[['','كل الأقسام'],['veg','خضر'],['fruit','فاكهة'],['field','حقلية']];
    var html='<span class="pr-sec-row">'+secs.map(function(x){
      return '<a href="#" data-sec="'+x[0]+'" class="'+(secFilter===x[0]?'active':'')+'">'+x[1]+'</a>';
    }).join('')+'</span>';
    html+='<a href="#" data-crop="" class="'+(cropFilter?'':'active')+'">كل المحاصيل <span style="opacity:.7">('+all.length+')</span></a>';
    shown.forEach(function(c){
      html+='<a href="#" data-crop="'+esc(c)+'" class="'+(cropFilter===c?'active':'')+'">'+esc(c)+' <span style="opacity:.7">('+counts[c]+')</span></a>';
    });
    elCrops.innerHTML=html;
    elCrops.querySelectorAll('a').forEach(function(a){
      a.addEventListener('click',function(e){
        e.preventDefault();
        var sec=a.getAttribute('data-sec');
        if(sec!==null){ secFilter=sec||''; openId=''; renderCrops(); return; }
        cropFilter=a.getAttribute('data-crop')||''; openId=''; renderCrops(); run();
      });
    });
  }

  function renderLayers(){
    if(!elLayers) return;
    var opts=[['both','الاتنين'],['2025','٢٠٢٥'],['2026','٢٠٢٦']];
    elLayers.innerHTML=opts.map(function(o){
      return '<a href="#" data-layer="'+o[0]+'" class="'+(layer===o[0]?'active':'')+'">'+o[1]+'</a>';
    }).join('');
    elLayers.querySelectorAll('a').forEach(function(a){
      a.addEventListener('click',function(e){
        e.preventDefault(); layer=a.getAttribute('data-layer'); openId='';
        refreshAll(); renderLayers(); renderCrops(); run();
      });
    });
  }

  function refreshAll(){
    if(layer==='2025') all=base.slice();
    else if(layer==='2026') all=b26.slice();
    else all=base.concat(b26);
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
    var head='<div class="rate-head"><h3>'+(t.length>=2?'نتايج البحث':'أكتر المستحضرات تسجيلًا على محاصيل')+'</h3><span>'+list.length+' مستحضر</span></div>';
    if(t.length>=2 && layer!=='2025' && !b26ready && loading26){
      head+='<p class="calc-out" style="margin:0 0 10px">بجهّز طبقة كتاب ٢٠٢٦… النتايج دي من ٢٠٢٥ لحد دلوقتي.</p>';
    }
    elRes.innerHTML = shown.length
      ? head + '<div class="prod-grid">'+shown.map(card).join('')+'</div>'
        + (list.length>shown.length?'<p class="h-more">بتشوف أول '+shown.length+' من '+list.length+' — حدّد البحث أو اختار محصول.</p>':'')
      : '<p class="calc-out">مفيش مستحضر مطابق. جرّب جزء من الاسم التجاري أو المادة الفعالة، أو اختار محصول من فوق.</p>';
    elSt.textContent = (t.length>=2 || cropFilter)
      ? (list.length+' مستحضر'+(cropFilter?' على '+cropFilter:'')+(layer==='2026'?' — كتاب ٢٠٢٦':''))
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

  function load26(){
    if(b26ready||loading26) return;
    loading26=true;
    fetch('data/book2026.json?v=385').then(function(r){ return r.json() }).then(function(d){
      meta26=d.meta||{};
      (meta26.sections||[]).forEach(function(s){ SECNAME[s.key]=s.name; });
      b26=(d.products||[]).map(function(p){ p.yr=2026; return p; });
      b26ready=true; loading26=false;
      refreshAll(); renderCrops(); run();
    }).catch(function(){ loading26=false; });
  }

  fetch('data/crops.json?v=385').then(function(r){ return r.json() }).then(function(list){
    (list||[]).forEach(function(c){ if(c&&c.name) SECMAP[norm(c.name)]=c.section||'veg'; });
    renderCrops();
  }).catch(function(){});

  var ARI={};
  fetch('data/actives-ar.json?v=385').then(function(r){ return r.json() }).then(function(d){
    Object.keys(d||{}).forEach(function(en){ ARI[norm(en)]=d[en]||[]; });
    base.forEach(function(p){ p.__hay=null; });
    b26.forEach(function(p){ p.__hay=null; });
    run();
  }).catch(function(){});

  /* المجموعات تتحمّل في الخلفية، وبعدها نعيد الرسم عشان عمود المجموعة يظهر */
  if(window.AgroGroups){ AgroGroups.load().then(function(){
    base.forEach(function(p){ p.__hay=null }); b26.forEach(function(p){ p.__hay=null });
    if(base.length){ renderCrops(); run(); }
  }); }

  fetch('data/products.json?v=385').then(function(r){ return r.json() }).then(function(d){
    meta=d.meta||{}; base=d.products||[];
    refreshAll();
    var qs=new URLSearchParams(location.search);
    var pre=qs.get('t')||qs.get('q')||qs.get('a')||'';
    var crop=qs.get('crop')||'';
    if(crop){ var hit=base.find(function(p){ return (p.crops||[]).some(function(c){ return c.crop_key===crop }) }); if(hit){ cropFilter=hit.crops.find(function(c){ return c.crop_key===crop }).crop; } }
    if(qs.get('p')) openId=qs.get('p');
    if(qs.get('y')==='2026'){ layer='2026'; }
    if(pre) elQ.value=pre;
    renderLayers(); renderCrops(); run();
    /* طبقة ٢٠٢٦ تتحمّل في الخلفية عشان البحث يبقى شامل من غير ما يبطّئ فتح الصفحة */
    if(layer!=='2025'){ setTimeout(load26, 400); }
    if(layer==='2026'){ load26(); }
  }).catch(function(){ elSt.textContent='مش قادر أحمّل بيانات المستحضرات. جرّب تحديث الصفحة.'; });
})();
