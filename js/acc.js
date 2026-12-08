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
