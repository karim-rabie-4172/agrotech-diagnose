/* مقارنة مبيدين جنب بعض — من data/products.json */
(function(){
  var root=document.getElementById('cmp'); if(!root) return;
  var st=document.createElement('style'); st.textContent='.cmp-open{display:inline-block;padding:3px 10px;border-radius:999px;background:#12513a;color:#fff;font-weight:800;font-size:12px;text-decoration:none}'; document.head.appendChild(st);
  var ALL=[], picks=[null,null];
  function esc(s){ return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]}) }
  function norm(s){ return String(s||'').toLowerCase().replace(/[\u064B-\u0652\u0640]/g,'').replace(/[أإآ]/g,'ا').replace(/ى/g,'ي').replace(/ة/g,'ه').replace(/\s+/g,' ').trim() }
  function hay(p){ return norm([p.trade,p.active,p.active_ar,(p.crop_names||[]).join(' ')].join(' ')) }

  function match(q){
    var t=norm(q); if(t.length<2) return [];
    return ALL.map(function(p){ var h=hay(p), s=h.indexOf(t)===0?0:(h.indexOf(t)>-1?1:9); return {p:p,s:s} })
      .filter(function(x){return x.s<9}).sort(function(a,b){ return a.s-b.s || b.p.n_crops-a.p.n_crops }).slice(0,8).map(function(x){return x.p});
  }

  function panel(i){
    var p=picks[i];
    var sel=p?('<div class="cmp-picked"><b>'+esc(p.trade)+'</b><span>'+esc(p.active)+(p.active_ar?' — '+esc(p.active_ar):'')+'</span>'
      +'<button type="button" class="cmp-change" data-i="'+i+'">تغيير</button></div>')
      :('<div class="cmp-search"><input type="search" data-i="'+i+'" placeholder="اسم تجاري أو مادة فعالة" aria-label="ابحث عن المستحضر '+(i+1)+'">'
        +'<div class="cmp-res" data-res="'+i+'"></div></div>');
    return '<div class="cmp-col"><h3>المستحضر '+(i+1)+'</h3>'+sel+'</div>';
  }
  function rowsOf(p){
    if(!p) return {};
    var crops=p.crops||[], rates={}, phis=[], pages=[], pfile='', ppage='';
    crops.forEach(function(c){
      if(c.rate) rates[c.rate]=1;
      if(c.phi!=null) phis.push(c.phi);
      if(c.page) pages.push(c.page);
      if(!pfile && c.file){ pfile=c.file; ppage=c.pdf_page||1; }
    });
    return {
      trade:p.trade, active:p.active, active_ar:p.active_ar||'غير مسجل', form:p.form||'غير مسجل',
      crops:(p.crop_names||[]).join(' · ')||'غير مسجل',
      n:p.n_crops,
      rate:Object.keys(rates).slice(0,3).join(' / ')||'غير مسجل',
      phi:phis.length?(Math.min.apply(null,phis)+'–'+Math.max.apply(null,phis)+' يوم'):'غير مسجل',
      page:pages.length?String(pages[0]):'غير مسجل',
      pageLink:pfile?('<a class="cmp-open" href="pdf/'+encodeURIComponent(pfile)+'#page='+encodeURIComponent(ppage)+'" target="_blank" rel="noopener">افتح</a>'):'غير مسجل',
      link:'products.html?p='+encodeURIComponent(p.id)
    };
  }
  function render(){
    var a=rowsOf(picks[0]), b=rowsOf(picks[1]);
    var defs=[['الاسم التجاري','trade'],['المادة الفعالة','active'],['المادة الفعالة بالعربي','active_ar'],['مجموعة المقاومة (FRAC/IRAC/HRAC)','group'],['التركيز/التحضير','form'],
              ['المحاصيل المسجّل عليها','crops'],['عدد المحاصيل','n'],['المعدل','rate'],['فترة الأمان (PHI)','phi'],['صفحة التفاصيل','page']];
    var body=defs.map(function(d){
      if(d[1]==='group'){
        var g0=(picks[0]&&window.AgroGroups)?AgroGroups.html(picks[0].active,[]):'—';
        var g1=(picks[1]&&window.AgroGroups)?AgroGroups.html(picks[1].active,[]):'—';
        return '<tr><th>'+d[0]+'</th><td>'+g0+'</td><td>'+g1+'</td></tr>';
      }
      var va=picks[0]?(d[1]==='page'?a.pageLink:esc(a[d[1]])):'—';
      var vb=picks[1]?(d[1]==='page'?b.pageLink:esc(b[d[1]])):'—';
      return '<tr><th>'+d[0]+'</th><td>'+va+'</td><td>'+vb+'</td></tr>';
    }).join('');
    root.innerHTML='<div class="cmp-heads">'+panel(0)+panel(1)+'</div>'
      +'<table class="cmp-table"><thead><tr><th>البند</th><th>'+(picks[0]?esc(picks[0].trade):'—')+'</th><th>'+(picks[1]?esc(picks[1].trade):'—')+'</th></tr></thead><tbody>'+body+'</tbody></table>'
      +(picks[0]||picks[1]?'<p class="cmp-links">'+(picks[0]?'<a href="'+a.link+'">افتح '+esc(picks[0].trade)+' في الدليل ←</a> ':'')+(picks[1]?'<a href="'+b.link+'">افتح '+esc(picks[1].trade)+' في الدليل ←</a>':'')+'</p>':'');
    [].forEach.call(root.querySelectorAll('.cmp-search input'),function(inp){
      inp.addEventListener('input',function(){
        var i=parseInt(inp.getAttribute('data-i'),10), list=match(inp.value), box=root.querySelector('[data-res="'+i+'"]');
        box.innerHTML=list.length?list.map(function(p){
          return '<button type="button" class="cmp-opt" data-i="'+i+'" data-id="'+esc(p.id)+'"><b>'+esc(p.trade)+'</b><span>'+esc(p.active)+' · '+p.n_crops+' محصول</span></button>';
        }).join(''):'<p class="calc-note">مفيش نتايج.</p>';
        [].forEach.call(box.querySelectorAll('.cmp-opt'),function(btn){
          btn.addEventListener('click',function(){
            var id=btn.getAttribute('data-id');
            picks[i]=ALL.filter(function(x){return x.id===id})[0]||null;
            render();
          });
        });
      });
    });
    [].forEach.call(root.querySelectorAll('.cmp-change'),function(b){
      b.addEventListener('click',function(){ picks[parseInt(b.getAttribute('data-i'),10)]=null; render(); });
    });
  }

  fetch('data/products.json?v=492').then(function(r){return r.json()}).then(function(d){
    ALL=d.products||[];
    var qs=new URLSearchParams(location.search), a=qs.get('a'), b=qs.get('b');
    if(a) picks[0]=ALL.filter(function(p){return p.id===a})[0]||null;
    if(b) picks[1]=ALL.filter(function(p){return p.id===b})[0]||null;
    if(!picks[0]&&!picks[1]){ picks[0]=ALL[0]||null; picks[1]=ALL[1]||null; }
    render();
  }).catch(function(){ root.innerHTML='<p class="calc-out">مش قادر أحمّل بيانات المستحضرات.</p>' });
  if(window.AgroGroups){ AgroGroups.load().then(function(){ try{ render(); }catch(e){} }); }
})();
