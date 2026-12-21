(function(){
  var CSS = ''
  + '.hg-dirs{display:inline-flex;align-items:center;gap:6px;flex:0 0 auto}'
  + '.hg-dirs a{height:40px;padding:0 12px;border-radius:12px;display:inline-flex;align-items:center;justify-content:center;'
  + 'background:rgba(255,255,255,.72);border:1px solid rgba(20,60,40,.20);color:#1B3B26;text-decoration:none;'
  + 'font-size:12.5px;font-weight:900;line-height:1;white-space:nowrap;'
  + '-webkit-backdrop-filter:blur(14px) saturate(130%);backdrop-filter:blur(14px) saturate(130%)}'
  + '.hg-dirs a.on{background:rgba(255,255,255,.88);border-color:rgba(20,60,40,.45)}'
  + '.hg-dirs a.gold{border-color:rgba(200,162,74,.85)}'
  + '@media(max-width:1120px){.hg-dirs a{height:34px;font-size:11.5px;padding:0 9px;border-radius:10px}}'
  + '.hg-dirs-btn{display:none;width:34px;height:34px;border-radius:10px;align-items:center;justify-content:center;'
  + 'background:rgba(255,255,255,.72);border:1px solid rgba(20,60,40,.20);color:#1B3B26;padding:0;cursor:pointer}'
  + '.hg-dirs-btn svg{width:17px;height:17px}'
  + '@media(max-width:760px){.hg-dirs a{display:none}.hg-dirs-btn{display:inline-flex}.hg-dirs{position:relative}}'
  + '.hg-dirs-pop{position:fixed;top:64px;left:10px;z-index:9999;display:none;flex-direction:column;gap:6px;padding:8px;'
  + 'border-radius:16px;background:rgba(255,255,255,.80);border:1px solid rgba(20,60,40,.25);'
  + '-webkit-backdrop-filter:blur(18px) saturate(140%);backdrop-filter:blur(18px) saturate(140%);'
  + 'box-shadow:0 18px 40px rgba(6,32,24,.28)}'
  + '.hg-dirs-pop.open{display:flex}'
  + '.hg-dirs-pop a{display:block;padding:11px 16px;border-radius:11px;text-decoration:none;color:#123a2b;'
  + 'font-size:13px;font-weight:900;white-space:nowrap;background:rgba(255,255,255,.55);border:1px solid rgba(20,60,40,.14)}'
  + '.hg-dirs-pop a.gold{border-color:rgba(200,162,74,.75)}';
  var IC = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 9l6 6 6-6"/></svg>';
  function go(){
    var t=document.querySelector('header.hg .hg-tools'); if(!t||t.querySelector('.hg-dirs')) return;
    var st=document.createElement('style'); st.textContent=CSS; document.head.appendChild(st);
    var here=(location.pathname.split('/').pop()||'index.html').toLowerCase();
    var box=document.createElement('div'); box.className='hg-dirs';
    var items=[['crops-pro.html','دليل المحاصيل',''],['amrad-pro.html','الأمراض والآفات',''],['library-pro.html','النسخة الاحترافية','gold']];
    var pop=document.createElement('div'); pop.className='hg-dirs-pop';
    items.forEach(function(it){
      var a=document.createElement('a'); a.href=it[0]; a.textContent=it[1]; if(it[2])a.className=it[2];
      if(here===it[0]) a.classList.add('on');
      box.appendChild(a);
      var b=document.createElement('a'); b.href=it[0]; b.textContent=it[1]; if(it[2])b.className=it[2];
      pop.appendChild(b);
    });
    var btn=document.createElement('button'); btn.type='button'; btn.className='hg-dirs-btn';
    btn.setAttribute('aria-label','الأقسام'); btn.innerHTML=IC;
    btn.addEventListener('click',function(e){e.stopPropagation(); pop.classList.toggle('open');});
    document.addEventListener('click',function(){ pop.classList.remove('open'); });
    box.appendChild(btn);
    t.appendChild(box);
    document.body.appendChild(pop);
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',go); else go();
})();
