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

  function esc(s){ return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]}) }
  function load(){ try{ return JSON.parse(localStorage.getItem(KEY)||'[]') }catch(e){ return [] } }
  function save(a){ try{ localStorage.setItem(KEY,JSON.stringify(a)) }catch(e){ alert('مش قادر أحفظ على الجهاز') } }
  function fmt(d){ return d.toLocaleDateString('ar-EG',{day:'numeric',month:'long',year:'numeric'}) }
  function addDays(iso,n){ var d=new Date(iso+'T00:00:00'); d.setDate(d.getDate()+n); return d }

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
    if(!p||!d){ outEl.textContent='اختار المحصول والمستحضر والتاريخ عشان يتحسب آخر يوم حصاد مسموح.'; return }
    if(p.phi==null){ outEl.textContent='فترة الأمان للمستحضر ده مش محددة في المصدر — راجع ملصق العبوة قبل الحصاد.'; return }
    outEl.innerHTML='آخر يوم حصاد مسموح: <b>'+fmt(addDays(d,p.phi))+'</b> (بعد '+p.phi+' يوم من الرش)';
  }
  function render(){
    var a=load().sort(function(x,y){ return (y.date||'').localeCompare(x.date||'') });
    if(!a.length){ listEl.innerHTML='<p class="calc-out">مفيش رشات مسجّلة لسه. أول رشة تكتبها هتظهر هنا بآخر يوم حصاد مسموح.</p>'; return }
    listEl.innerHTML='<div class="sl-rows">'+a.map(function(r,i){
      var ok=r.phi!=null, until=ok?fmt(addDays(r.date,r.phi)):'—';
      var days=ok?Math.ceil((addDays(r.date,r.phi)-new Date())/86400000):null;
      var state=!ok?'<span class="sl-flag warn">فترة الأمان غير محددة</span>'
        : (days>0?'<span class="sl-flag wait">فاضل '+days+' يوم</span>':'<span class="sl-flag ok">مسموح الحصاد</span>');
      return '<div class="sl-row"><div class="sl-main"><b>'+esc(r.trade)+'</b>'
        +'<span class="sl-meta">'+esc(r.crop)+' · '+esc(r.date)+' · '+esc(r.rate||'—')+(r.area?' · '+esc(r.area):'')+'</span>'
        +'<span class="sl-meta">آخر يوم حصاد: <b>'+until+'</b>'+(r.note?' — '+esc(r.note):'')+'</span></div>'
        +'<div class="sl-side">'+state+'<button type="button" class="sl-del" data-i="'+i+'" aria-label="حذف">حذف</button></div></div>';
    }).join('')+'</div>';
    [].forEach.call(listEl.querySelectorAll('.sl-del'),function(b){
      b.addEventListener('click',function(){
        var a2=load().sort(function(x,y){ return (y.date||'').localeCompare(x.date||'') });
        a2.splice(parseInt(b.getAttribute('data-i'),10),1); save(a2); render();
      });
    });
  }
  form.addEventListener('submit',function(e){
    e.preventDefault();
    var p=currentProduct();
    if(!cropSel.value||!p||!dateIn.value){ statEl.textContent='كمّل المحصول والمستحضر والتاريخ.'; return }
    var a=load();
    a.push({crop:byCrop[cropSel.value].name, trade:p.trade, active:p.active, phi:p.phi, date:dateIn.value,
            rate:rateIn.value.trim()||p.rate||'', area:areaIn.value.trim(), note:noteIn.value.trim(), at:Date.now()});
    save(a); rateIn.value=''; noteIn.value=''; statEl.textContent='اتسجلت الرشة.'; render();
  });
  cropSel.addEventListener('change',function(){ fillProds(); preview(); });
  prodSel.addEventListener('change',preview); dateIn.addEventListener('change',preview);
  document.getElementById('sl-export').addEventListener('click',function(){
    var a=load().sort(function(x,y){ return (y.date||'').localeCompare(x.date||'') });
    var rows=[['التاريخ','المحصول','المستحضر','المادة الفعالة','المعدل','المساحة','فترة الأمان','آخر يوم حصاد','ملاحظات']];
    a.forEach(function(r){ rows.push([r.date,r.crop,r.trade,r.active,r.rate,r.area||'',r.phi==null?'':r.phi,
      r.phi==null?'':addDays(r.date,r.phi).toISOString().slice(0,10), r.note||'']) });
    var csv='\uFEFF'+rows.map(function(r){ return r.map(function(c){ return '"'+String(c).replace(/"/g,'""')+'"' }).join(',') }).join('\n');
    var blob=new Blob([csv],{type:'text/csv;charset=utf-8'});
    var a2=document.createElement('a'); a2.href=URL.createObjectURL(blob); a2.download='سجل-الرشات.csv'; a2.click();
  });
  document.getElementById('sl-clear').addEventListener('click',function(){
    if(confirm('متأكد إنك عايز تمسح كل السجل من الجهاز؟')){ save([]); render(); }
  });
  var t=new Date(); dateIn.value=t.getFullYear()+'-'+String(t.getMonth()+1).padStart(2,'0')+'-'+String(t.getDate()).padStart(2,'0');
  fetch('data/products.json?v=189').then(function(r){return r.json()}).then(function(d){
    DATA=d; build(); fillProds(); preview(); render();
    statEl.textContent='السجل محفوظ على جهازك انت بس — مفيش حاجة بتتبعت للسيرفر.';
  }).catch(function(){ statEl.textContent='مش قادر أحمّل بيانات المستحضرات.' });
})();
