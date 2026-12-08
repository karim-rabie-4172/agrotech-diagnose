/* collapses each calculator behind a clear toggle button; content stays in the HTML */
(function(){
  var n=0;
  function txt(el){ return (el && el.textContent || '').replace(/\s+/g,' ').trim(); }
  function panelFor(headEl){
    var panel=document.createElement('div'); panel.className='acc-panel';
    var inner=document.createElement('div'); inner.className='acc-inner';
    panel.appendChild(inner);
    headEl.parentNode.insertBefore(panel, headEl.nextSibling);
    return {panel:panel, inner:inner};
  }
  function buttonFor(head, panel, label){
    n++;
    panel.id = panel.id || ('acc-panel-'+n);
    var btn=document.createElement('button');
    btn.type='button'; btn.className='acc-hit';
    btn.setAttribute('aria-expanded','false');
    btn.setAttribute('aria-controls', panel.id);
    btn.setAttribute('aria-label','افتح أو اقفل '+label);
    btn.innerHTML='<span class="acc-arrow" aria-hidden="true"></span>';
    head.appendChild(btn);
    head.classList.add('acc-toggle');
    btn.addEventListener('click', function(){
      var open = btn.getAttribute('aria-expanded')==='true';
      btn.setAttribute('aria-expanded', open?'false':'true');
      panel.classList.toggle('open', !open);
    });
  }
  function moveSiblings(inner, start, stop){
    var cur=start;
    while(cur && cur!==stop){ var next=cur.nextElementSibling; inner.appendChild(cur); cur=next; }
  }
  function byGroups(heads){
    heads.forEach(function(head){
      if(!head.parentNode) return;
      var start=head.nextElementSibling, stop=null, s=start;
      while(s){ if(s.classList && s.classList.contains('group-head')){ stop=s; break; } s=s.nextElementSibling; }
      var p=panelFor(head);
      moveSiblings(p.inner, start, stop);
      buttonFor(head, p.panel, txt(head.querySelector('h3')) || 'الحاسبة');
    });
  }
  function single(card){
    var head=document.createElement('div');
    head.className='group-head acc-toggle';
    var h3=document.createElement('h3');
    var h1=document.querySelector('h1');
    h3.textContent = h1 ? txt(h1) : 'احسب';
    head.appendChild(h3);
    card.parentNode.insertBefore(head, card);
    var start=card;
    var p=panelFor(head);
    moveSiblings(p.inner, start, null);
    buttonFor(head, p.panel, txt(h3));
  }
  function init(){
    var heads=[].slice.call(document.querySelectorAll('.group-head')).filter(function(h){
      var s=h.nextElementSibling; return s && (s.classList.contains('calc-card') || s.querySelector && s.querySelector('.calc-card'));
    });
    if(heads.length){ byGroups(heads); return; }
    var card=document.querySelector('.calc-card');
    if(card) single(card);
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();

/* «برنامج الإضافة بالمراحل» في صفحة التسميد بيترسم بالجافاسكربت — بنعمله زرار برضه */
(function(){
  var seq=0;
  function t(el){ return (el && el.textContent || '').replace(/\s+/g,' ').trim(); }
  function convert(head){
    if(!head || head.classList.contains('acc-toggle')) return;
    var h3=head.querySelector('h3'); if(!h3) return;
    if(t(h3).indexOf('برنامج الإضافة')!==0) return;
    var start=head.nextElementSibling, stop=null, s=start;
    while(s){ if(s.classList && s.classList.contains('group-head')){ stop=s; break; } s=s.nextElementSibling; }
    if(!start) return;
    var panel=document.createElement('div'); panel.className='acc-panel';
    panel.id='acc-prog-'+(++seq);
    var inner=document.createElement('div'); inner.className='acc-inner';
    panel.appendChild(inner);
    head.parentNode.insertBefore(panel, head.nextSibling);
    var cur=start;
    while(cur && cur!==stop){ var nx=cur.nextElementSibling; inner.appendChild(cur); cur=nx; }
    var btn=document.createElement('button');
    btn.type='button'; btn.className='acc-hit';
    btn.setAttribute('aria-expanded','false');
    btn.setAttribute('aria-controls', panel.id);
    btn.setAttribute('aria-label','افتح أو اقفل برنامج الإضافة بالمراحل');
    btn.innerHTML='<span class="acc-arrow" aria-hidden="true"></span>';
    head.appendChild(btn);
    head.classList.add('acc-toggle');
    btn.addEventListener('click', function(){
      var open = btn.getAttribute('aria-expanded')==='true';
      btn.setAttribute('aria-expanded', open?'false':'true');
      panel.classList.toggle('open', !open);
    });
  }
  function scan(root){
    var list=root.querySelectorAll ? root.querySelectorAll('.group-head') : [];
    for(var i=0;i<list.length;i++) convert(list[i]);
  }
  function start(){
    scan(document);
    var mo=new MutationObserver(function(muts){
      muts.forEach(function(m){
        Array.prototype.forEach.call(m.addedNodes, function(nd){
          if(nd.nodeType!==1) return;
          if(nd.classList && nd.classList.contains('group-head')) convert(nd);
          scan(nd);
        });
      });
    });
    mo.observe(document.body,{childList:true,subtree:true});
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',start); else start();
})();

/* فهرس الأمراض: قايمة «أمراض الخيار والباذنجان والخس والكوسة» تبقى زرار واحد والمحتوى يفضل في الـHTML */
(function(){
  var seq=0;
  function t(el){ return (el && el.textContent || '').replace(/\s+/g,' ').trim(); }
  function convert(h){
    if(!h || h.classList.contains('acc-toggle')) return;
    var start=h.nextElementSibling;
    if(!start) return;
    var isGrid=start.classList.contains('crop-grid');
    if(!start.classList.contains('sl-rows') && !isGrid) return;
    var rows=start.querySelectorAll(isGrid?'.crop-chip':'.sl-row').length;
    var stop=null, s=start;
    while(s){ if(s.tagName==='H2' || s.tagName==='FOOTER' || s.tagName==='SCRIPT'){ stop=s; break; } s=s.nextElementSibling; }
    var panel=document.createElement('div'); panel.className='acc-panel';
    panel.id='acc-dix-'+(++seq);
    var inner=document.createElement('div'); inner.className='acc-inner';
    panel.appendChild(inner);
    h.parentNode.insertBefore(panel, start);
    var cur=start;
    while(cur && cur!==stop){ var nx=cur.nextElementSibling; inner.appendChild(cur); cur=nx; }
    var btn=document.createElement('button');
    btn.type='button'; btn.className='acc-hit';
    btn.setAttribute('aria-expanded','false');
    btn.setAttribute('aria-controls', panel.id);
    btn.setAttribute('aria-label','افتح أو اقفل '+t(h));
    btn.innerHTML='<span class="acc-arrow" aria-hidden="true"></span>';
    if(!/\(\s*[0-9٠-٩]+\s*\)/.test(t(h))){
      var badge=document.createElement('span'); badge.className='group-count'; badge.textContent=rows;
      h.appendChild(badge);
    }
    h.appendChild(btn);
    h.classList.add('acc-toggle');
    btn.addEventListener('click', function(){
      var open = btn.getAttribute('aria-expanded')==='true';
      btn.setAttribute('aria-expanded', open?'false':'true');
      panel.classList.toggle('open', !open);
    });
  }
  function oneAccordion(heads){
    var first=heads[0];
    var total=0;
    heads.forEach(function(h){ var g=h.nextElementSibling; if(g) total+=g.querySelectorAll('.crop-chip').length; });
    var head=document.createElement('div'); head.className='group-head acc-toggle';
    var h3=document.createElement('h3'); h3.textContent='الأمراض';
    var badge=document.createElement('span'); badge.className='group-count'; badge.textContent=total;
    head.appendChild(h3); head.appendChild(badge);
    var panel=document.createElement('div'); panel.className='acc-panel'; panel.id='acc-dix-all';
    var inner=document.createElement('div'); inner.className='acc-inner';
    panel.appendChild(inner);
    first.parentNode.insertBefore(head, first);
    first.parentNode.insertBefore(panel, first);
    var lastGrid=heads[heads.length-1].nextElementSibling;
    var cur=first;
    while(cur){ var nx=cur.nextElementSibling; inner.appendChild(cur); if(cur===lastGrid) break; cur=nx; }
    var btn=document.createElement('button');
    btn.type='button'; btn.className='acc-hit';
    btn.setAttribute('aria-expanded','false');
    btn.setAttribute('aria-controls',panel.id);
    btn.setAttribute('aria-label','افتح أو اقفل كل الأمراض');
    btn.innerHTML='<span class="acc-arrow" aria-hidden="true"></span>';
    head.appendChild(btn);
    btn.addEventListener('click', function(){
      var open=btn.getAttribute('aria-expanded')==='true';
      btn.setAttribute('aria-expanded', open?'false':'true');
      panel.classList.toggle('open', !open);
    });
  }
  function init(){
    var heads=[].slice.call(document.querySelectorAll('h2#new-diseases, h2[data-acc], .library-page h2')).filter(function(h){
      var n=h.nextElementSibling; return n && (n.classList.contains('crop-grid') || n.classList.contains('sl-rows'));
    });
    if(heads.length>1){ oneAccordion(heads); return; }
    heads.forEach(convert);
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
