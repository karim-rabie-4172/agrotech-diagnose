/* حاسبة خلط التنك: كمية المبيد لكل ١٠٠ و٢٠٠ لتر ولكل فدان — من معدلات المكتبة */
(function(){
  var q=document.getElementById('tk-q'), res=document.getElementById('tk-res'), out=document.getElementById('tk-out');
  var tank=document.getElementById('tk-tank'), fed=document.getElementById('tk-fed');
  if(!q||!res) return;
  var ALL=[], pick=null;
  function esc(s){ return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]}) }
  function norm(s){ return String(s||'').toLowerCase().replace(/[\u064B-\u0652\u0640]/g,'').replace(/[أإآ]/g,'ا').replace(/ى/g,'ي').replace(/ة/g,'ه').replace(/\s+/g,' ').trim() }
  function arDigits(s){ return String(s||'').replace(/[\u0660-\u0669]/g,function(d){return String(d.charCodeAt(0)-0x0660)}).replace(/[\u06F0-\u06F9]/g,function(d){return String(d.charCodeAt(0)-0x06F0)}) }

  /* يقرأ المعدل: كمية + وحدة + أساس (لكل ١٠٠ لتر / للفدان / لكجم تقاوي) */
  function parseRate(r){
    var s=arDigits(r||'').replace(/[\u200e\u200f]/g,'');
    var m=s.match(/([\d.]+)\s*(سم3|سم³|مل|جم|كجم|لتر|ل)/);
    if(!m) return null;
    var amt=parseFloat(m[1]), unit=m[2];
    var basis=/100\s*لتر|١٠٠\s*لتر/.test(s)?'100L':(/فدان/.test(s)?'fed':(/كجم\s*تقاوي|كجم تقاوى/.test(s)?'seed':'other'));
    return {amt:amt,unit:unit,basis:basis,raw:s};
  }
  function fmt(n){ return (Math.round(n*100)/100).toString() }

  function rowsFor(p, c){
    var r=parseRate(c.rate); if(!r) return '';
    var T=parseFloat(tank.value)||0, F=parseFloat(fed.value)||0;
    var per100=null, per200=null, perTank=null, perFed=null;
    if(r.basis==='100L'){
      per100=r.amt; per200=r.amt*2;
      if(T) perTank=r.amt*T/100;
      if(F) perFed=r.amt*F/100;
    } else if(r.basis==='fed'){
      perFed=r.amt;
      if(T&&F) perTank=r.amt*T/F;
    }
    var cells='';
    if(per100!=null) cells+='<div class="tk-cell"><b>'+fmt(per100)+' '+r.unit+'</b><span>لكل ١٠٠ لتر ماء</span></div>';
    if(per200!=null) cells+='<div class="tk-cell"><b>'+fmt(per200)+' '+r.unit+'</b><span>لكل ٢٠٠ لتر ماء</span></div>';
    if(perTank!=null) cells+='<div class="tk-cell"><b>'+fmt(perTank)+' '+r.unit+'</b><span>للتنك ('+fmt(T)+' لتر)</span></div>';
    if(perFed!=null) cells+='<div class="tk-cell"><b>'+fmt(perFed)+' '+r.unit+'</b><span>للفدان</span></div>';
    if(!cells) cells+='<div class="tk-cell"><b>'+esc(c.rate)+'</b><span>المعدل زي ما هو في الجدول — مش بيتحول لتنك</span></div>';
    return '<div class="tk-row"><div class="tk-head"><b>'+esc(p.trade)+'</b><span>'+esc(c.crop)+(c.pest?' — '+esc(c.pest):'')+' · أمان '+(c.phi!=null?c.phi+' يوم':'—')+'</span><span class="tk-src">المعدل في الجدول: '+esc(c.rate||'—')+'</span></div><div class="tk-cells">'+cells+'</div></div>';
  }

  function render(){
    if(!pick){ res.innerHTML=''; out.textContent='اختار المستحضر الأول.'; return }
    var rows=(pick.crops||[]).map(function(c){ return rowsFor(pick,c) }).filter(Boolean).join('');
    res.innerHTML='<div class="cmp-picked" style="margin-bottom:8px"><b>'+esc(pick.trade)+'</b><span>'+esc(pick.active)+(pick.active_ar?' — '+esc(pick.active_ar):'')+'</span><button type="button" class="cmp-change" id="tk-change">تغيير</button></div>'
      +'<div class="tk-rows">'+(rows||'<p class="calc-note">المعدلات المسجّلة للمستحضر ده مش قابلة للتحويل لحجم تنك — راجع الجدول في دليل المستحضرات.</p>')+'</div>';
    out.innerHTML='الكمية محسوبة من معدل الجدول'+(parseFloat(tank.value)?' لحجم تنك '+esc(tank.value)+' لتر':'')+'.';
    var ch=document.getElementById('tk-change');
    if(ch) ch.addEventListener('click',function(){ pick=null; q.value=''; res.innerHTML=''; out.textContent='اختار المستحضر الأول.'; q.focus(); });
  }

  var timer=null;
  q.addEventListener('input',function(){
    clearTimeout(timer);
    timer=setTimeout(function(){
      var t=norm(q.value); if(t.length<2){ res.innerHTML=''; out.textContent='اكتب حرفين على الأقل.'; return }
      var list=ALL.map(function(p){
        var h=norm([p.trade,p.active,p.active_ar].join(' '));
        return {p:p,s:h.indexOf(t)===0?0:(h.indexOf(t)>-1?1:9)};
      }).filter(function(x){return x.s<9}).sort(function(a,b){return a.s-b.s||b.p.n_crops-a.p.n_crops}).slice(0,6);
      if(!list.length){ res.innerHTML='<p class="calc-note">مفيش مستحضر بالاسم ده.</p>'; return }
      res.innerHTML=list.map(function(x){
        return '<button type="button" class="cmp-opt" data-id="'+esc(x.p.id)+'"><b>'+esc(x.p.trade)+'</b><span>'+esc(x.p.active)+' · '+x.p.n_crops+' محصول</span></button>';
      }).join('');
      [].forEach.call(res.querySelectorAll('.cmp-opt'),function(b){
        b.addEventListener('click',function(){
          pick=ALL.filter(function(x){return x.id===b.getAttribute('data-id')})[0]||null;
          render();
        });
      });
    },120);
  });
  tank.addEventListener('input',render); fed.addEventListener('input',render);

  fetch('data/products.json?v=340').then(function(r){return r.json()}).then(function(d){ ALL=d.products||[]; }).catch(function(){ out.textContent='مش قادر أحمّل بيانات المستحضرات.' });
})();
