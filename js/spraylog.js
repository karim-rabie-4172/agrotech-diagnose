/* سجل الرشات: يتخزن على جهاز المستخدم فقط، ويحسب آخر يوم حصاد مسموح من فترة الأمان */
(function(){
  var form=document.getElementById('sl-form'); if(!form) return;
  var cropSel=document.getElementById('sl-crop'), prodSel=document.getElementById('sl-prod'),
      dateIn=document.getElementById('sl-date'), rateIn=document.getElementById('sl-rate'),
      areaIn=document.getElementById('sl-area'), noteIn=document.getElementById('sl-note'),
      listEl=document.getElementById('sl-list'), outEl=document.getElementById('sl-out'),
      statEl=document.getElementById('sl-status');
  var KEY='agrotech-spray-log-v1';
  var DATA=null, byCrop={}, crops=[];
  var byActive=null, canon={}, aliases={};

  function esc(s){ return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]}) }
  function load(){ try{ return JSON.parse(localStorage.getItem(KEY)||'[]') }catch(e){ return [] } }
  function save(a){ try{ localStorage.setItem(KEY,JSON.stringify(a)) }catch(e){ alert('مش قادر أحفظ على الجهاز') } }
  function fmt(d){ return d.toLocaleDateString('ar-EG',{day:'numeric',month:'long',year:'numeric'}) }
  function addDays(iso,n){ var d=new Date(iso+'T00:00:00'); d.setDate(d.getDate()+n); return d }

  /* ---- مجموعات المقاومة (FRAC / IRAC / HRAC) من بيانات الموقع ---- */
  function normActive(a){ a=String(a||'').trim().toLowerCase(); if(aliases[a]) return aliases[a]; return canon[a]||a }
  function splitActive(active){
    return String(active||'').replace(/[–—]/g,'+').split('+').map(function(t){
      return t.replace(/\s*\d+([.,]\d+)?\s*%?\s*$/,'').replace(/\s*EC\s*$/i,'').trim();
    }).filter(Boolean);
  }
  function groupsFor(active){
    if(!byActive) return null;
    var ps=splitActive(active); if(!ps.length) return null;
    var out=[];
    for(var i=0;i<ps.length;i++){
      var g=byActive[normActive(ps[i])];
      if(!g||!g.length) return null;   /* أي جزء مش معروف → مفيش تحذير */
      for(var j=0;j<g.length;j++) out.push(g[j]);
    }
    var seen={}, uniq=[];
    out.forEach(function(x){ var k=x.committee+'|'+x.code; if(!seen[k]){seen[k]=1;uniq.push(x)} });
    return uniq.length?uniq:null;
  }
  function groupLabel(g){ return g.committee+' '+g.code }
  function lastSpray(cropName){
    var a=load().filter(function(r){ return r.crop===cropName && r.date });
    if(!a.length) return null;
    a.sort(function(x,y){ return (y.date||'').localeCompare(x.date||'') });
    return a[0];
  }
  function repeatWarn(active, cropName){
    var mine=groupsFor(active); if(!mine) return '';
    var last=lastSpray(cropName); if(!last) return '';
    var theirs=last.groups||groupsFor(last.active);
    if(!theirs||!theirs.length) return '';
    var hit=null;
    mine.forEach(function(m){ theirs.forEach(function(t){ if(m.committee===t.committee && m.code===t.code) hit=m }) });
    if(!hit) return '';
    return '<div class="sl-groupwarn">⚠ آخر رشة مسجّلة على '+esc(cropName)+' كانت بمستحضر من نفس مجموعة المقاومة ('+esc(groupLabel(hit))+').<br>'
      +'<span style="font-weight:600">الأفضل تغيّر المجموعة في الرشة الجاية عشان المقاومة. المجموعة دي مصدرها تصنيف '+esc(hit.committee)+' في بيانات الموقع.</span></div>';
  }

  /* ---- تذكير تليجرام على نفس البوت ---- */
  function tgLink(crop, days){
    var b='';
    try{ b=btoa(unescape(encodeURIComponent(crop))); }catch(e){ b=''; }
    b=b.replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'');
    return 'https://t.me/AgroTech_Help_bot?start=phi_'+b+'_'+Math.max(0,Math.round(days));
  }
  function tgNote(msg){
    var n=document.getElementById('sl-tg-note');
    if(!n){ n=document.createElement('p'); n.id='sl-tg-note'; n.className='calc-note'; if(listEl&&listEl.parentNode) listEl.parentNode.insertBefore(n,listEl.nextSibling); }
    n.innerHTML=msg;
  }

  function build(){
    var map={};
    (DATA.products||[]).forEach(function(p){
      (p.crops||[]).forEach(function(c){
        if(!c.crop) return;
        var k=c.crop_key||c.crop;
        if(!map[k]) map[k]={name:c.crop,key:k,prods:[]};
        if(!map[k].prods.some(function(x){return x.trade===p.trade && x.phi===c.phi}))
          map[k].prods.push({trade:p.trade,active:p.active,active_ar:p.active_ar,rate:c.rate,phi:c.phi,pest:c.pest});
      });
    });
    crops=Object.keys(map).map(function(k){return map[k]}).sort(function(a,b){return b.prods.length-a.prods.length});
    byCrop=map;
    cropSel.innerHTML='<option value="">اختار المحصول</option>'+crops.map(function(c){
      return '<option value="'+esc(c.key)+'">'+esc(c.name)+' ('+c.prods.length+')</option>';
    }).join('');
  }
  function fillProds(){
    var c=byCrop[cropSel.value];
    prodSel.innerHTML='<option value="">اختار المستحضر</option>';
    if(!c){ prodSel.disabled=true; return }
    prodSel.disabled=false;
    c.prods.slice().sort(function(a,b){return (a.trade<b.trade?-1:1)}).forEach(function(p,i){
      prodSel.innerHTML+='<option value="'+i+'">'+esc(p.trade)+(p.phi!=null?' — أمان '+p.phi+' يوم':' — أمان غير محدد')+'</option>';
    });
  }
  function currentProduct(){
    var c=byCrop[cropSel.value]; if(!c) return null;
    var i=parseInt(prodSel.value,10); if(isNaN(i)) return null;
    var sorted=c.prods.slice().sort(function(a,b){return (a.trade<b.trade?-1:1)});
    return sorted[i]||null;
  }
  function preview(){
    var p=currentProduct(), d=dateIn.value;
    if(!p||!d){ outEl.innerHTML='اختار المحصول والمستحضر والتاريخ عشان يتحسب آخر يوم حصاد مسموح.'; return }
    var warn=repeatWarn(p.active, byCrop[cropSel.value].name);
    if(p.phi==null){ outEl.innerHTML=warn+'<span>فترة الأمان للمستحضر ده مش محددة في البيانات — راجع ملصق العبوة قبل الحصاد.</span>'; return }
    outEl.innerHTML=warn+'آخر يوم حصاد مسموح: <b>'+fmt(addDays(d,p.phi))+'</b> (بعد '+p.phi+' يوم من الرش)';
  }
  function render(){
    var a=load().sort(function(x,y){ return (y.date||'').localeCompare(x.date||'') });
    var cnt=document.getElementById('sl-count');
    if(cnt) cnt.textContent=a.length?a.length+' رشة':'';
    if(!a.length){ listEl.innerHTML='<p class="calc-out">مفيش رشات مسجّلة لسه. أول رشة تكتبها هتظهر هنا بآخر يوم حصاد مسموح.</p>'; return }
    listEl.innerHTML='<div class="sl-rows">'+a.map(function(r,i){
      var ok=r.phi!=null, until=ok?fmt(addDays(r.date,r.phi)):'—';
      var days=ok?Math.ceil((addDays(r.date,r.phi)-new Date())/86400000):null;
      var state=!ok?'<span class="sl-flag warn">فترة الأمان غير محددة</span>'
        : (days>0?'<span class="sl-flag wait">فاضل '+days+' يوم</span>':'<span class="sl-flag ok">مسموح الحصاد</span>');
      var tg=(ok&&days>0)?'<a class="sl-tg" href="'+tgLink(r.crop,days)+'" target="_blank" rel="noopener" data-tg="1">ذكّرني على تليجرام</a>':'';
      return '<div class="sl-row"><div class="sl-main"><b>'+esc(r.trade)+'</b>'
        +'<span class="sl-meta">'+esc(r.crop)+' · '+esc(r.date)+' · '+esc(r.rate||'—')+(r.area?' · '+esc(r.area):'')+'</span>'
        +'<span class="sl-meta">آخر يوم حصاد: <b>'+until+'</b>'+(r.note?' — '+esc(r.note):'')+'</span></div>'
        +'<div class="sl-side">'+state+tg+'<button type="button" class="sl-del" data-i="'+i+'" aria-label="حذف">حذف</button></div></div>';
    }).join('')+'</div>';
    [].forEach.call(listEl.querySelectorAll('.sl-del'),function(b){
      b.addEventListener('click',function(){
        var a2=load().sort(function(x,y){ return (y.date||'').localeCompare(x.date||'') });
        a2.splice(parseInt(b.getAttribute('data-i'),10),1); save(a2); render();
      });
    });
    [].forEach.call(listEl.querySelectorAll('.sl-tg'),function(b){
      b.addEventListener('click',function(){
        tgNote('لو تليجرام مفتحش أو البوت مردش عليك، افتح <a href="https://t.me/AgroTech_Help_bot" target="_blank" rel="noopener">@AgroTech_Help_bot</a> وابعتله <b>/start</b> الأول، وبعدها ارجع اضغط «ذكّرني على تليجرام» تاني.');
      });
    });
  }
  form.addEventListener('submit',function(e){
    e.preventDefault();
    var p=currentProduct();
    if(!cropSel.value||!p||!dateIn.value){ statEl.textContent='كمّل المحصول والمستحضر والتاريخ.'; return }
    var a=load();
    a.push({crop:byCrop[cropSel.value].name, trade:p.trade, active:p.active, phi:p.phi, date:dateIn.value,
            rate:rateIn.value.trim()||p.rate||'', area:areaIn.value.trim(), note:noteIn.value.trim(),
            groups:groupsFor(p.active), at:Date.now()});
    save(a); rateIn.value=''; noteIn.value=''; statEl.textContent='اتسجلت الرشة.'; render();
  });
  cropSel.addEventListener('change',function(){ fillProds(); preview(); });
  prodSel.addEventListener('change',preview); dateIn.addEventListener('change',preview);
  document.getElementById('sl-export').addEventListener('click',function(){
    var a=load().sort(function(x,y){ return (y.date||'').localeCompare(x.date||'') });
    var rows=[['التاريخ','المحصول','المستحضر','المادة الفعالة','مجموعة المقاومة','المعدل','المساحة','فترة الأمان','آخر يوم حصاد','ملاحظات']];
    a.forEach(function(r){
      var gs=(r.groups||groupsFor(r.active)||[]).map(groupLabel).join(' + ');
      rows.push([r.date,r.crop,r.trade,r.active,gs,r.rate,r.area||'',r.phi==null?'':r.phi,
        r.phi==null?'':addDays(r.date,r.phi).toISOString().slice(0,10), r.note||'']);
    });
    var csv='\uFEFF'+rows.map(function(r){ return r.map(function(c){ return '"'+String(c).replace(/"/g,'""')+'"' }).join(',') }).join('\n');
    var blob=new Blob([csv],{type:'text/csv;charset=utf-8'});
    var a2=document.createElement('a'); a2.href=URL.createObjectURL(blob); a2.download='سجل-الرشات.csv'; a2.click();
  });
  document.getElementById('sl-clear').addEventListener('click',function(){
    if(confirm('متأكد إنك عايز تمسح كل السجل من الجهاز؟')){ save([]); render(); }
  });
  var t=new Date(); dateIn.value=t.getFullYear()+'-'+String(t.getMonth()+1).padStart(2,'0')+'-'+String(t.getDate()).padStart(2,'0');
  Promise.all([
    fetch('data/products.json?v=484').then(function(r){return r.json()}),
    fetch('data/active-groups.json?v=484').then(function(r){return r.json()}).catch(function(){return null}),
    fetch('data/active-aliases.json?v=484').then(function(r){return r.json()}).catch(function(){return null})
  ]).then(function(res){
    DATA=res[0];
    var g=res[1], al=res[2];
    if(g&&g.by_active){ byActive=g.by_active; canon=g.canonical||{} }
    if(al&&al.aliases){ aliases=al.aliases }
    build(); fillProds(); preview(); render();
    statEl.textContent='السجل محفوظ على جهازك انت بس — مفيش حاجة بتتبعت للسيرفر.';
  }).catch(function(){ statEl.textContent='مش قادر أحمّل بيانات المستحضرات.' });
})();
