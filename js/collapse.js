/* collapsible blocks: crop product tables + the CV card on about.html. Content stays in the HTML. */
(function(){
  var n=0;
  function addToggle(head, panel, label, openByDefault){
    n++;
    panel.id = panel.id || ('cl-panel-'+n);
    var btn=document.createElement('button');
    btn.type='button'; btn.className='acc-hit';
    btn.setAttribute('aria-expanded', openByDefault?'true':'false');
    if(openByDefault) panel.classList.add('open');
    btn.setAttribute('aria-controls', panel.id);
    btn.setAttribute('aria-label','افتح أو اقفل '+label);
    btn.innerHTML='<span class="acc-arrow" aria-hidden="true"></span>';
    head.appendChild(btn);
    head.classList.add('acc-toggle');
    btn.addEventListener('click', function(ev){
      ev.preventDefault();
      var open = btn.getAttribute('aria-expanded')==='true';
      btn.setAttribute('aria-expanded', open?'false':'true');
      panel.classList.toggle('open', !open);
    });
  }
  function wrapFirst(target){
    var panel=document.createElement('div'); panel.className='acc-panel';
    var inner=document.createElement('div'); inner.className='acc-inner';
    panel.appendChild(inner);
    target.parentNode.insertBefore(panel, target);
    inner.appendChild(target);
    return panel;
  }
  function init(){
    var wraps=document.querySelectorAll('.refs-wrap');
    for(var i=0;i<wraps.length;i++){
      var w=wraps[i], h=w.previousElementSibling;
      if(!h || !/^H[2-3]$/.test(h.tagName)) continue;
      if(!/مستحضرات/.test(h.textContent)) continue;
      var panel=wrapFirst(w);
      addToggle(h, panel, h.textContent.trim(), true);
    }
    var weeds=[].slice.call(document.querySelectorAll('h2')).filter(function(h){
      return /^الحشائش في/.test((h.textContent||'').trim()) && !h.classList.contains('acc-toggle');
    });
    weeds.forEach(function(h){
      var panel=document.createElement('div'); panel.className='acc-panel';
      var inner=document.createElement('div'); inner.className='acc-inner';
      panel.appendChild(inner);
      h.parentNode.insertBefore(panel, h.nextSibling);
      var cur=panel.nextElementSibling;
      while(cur && !/^H2$/.test(cur.tagName)){ var nx=cur.nextElementSibling; inner.appendChild(cur); cur=nx; }
      if(inner.children.length) addToggle(h, panel, (h.textContent||'').trim(), true);
      else panel.parentNode.removeChild(panel);
    });
    var card=document.getElementById('who-profile');
    if(card){
      var loc=card.querySelector('.who-loc');
      if(loc){
        var p2=document.createElement('div'); p2.className='acc-panel';
        var in2=document.createElement('div'); in2.className='acc-inner';
        p2.appendChild(in2); loc.parentNode.insertBefore(p2, loc); in2.appendChild(loc);
        addToggle(card, p2, 'معلومات كريم ربيع');
      }
    }
    var blocks=[].slice.call(document.querySelectorAll('.cv-block'));
    blocks.forEach(function(b){
      var h=b.querySelector('.cv-h'); if(!h) return;
      var start=h.nextElementSibling; if(!start) return;
      var stop=null, s2=start;
      while(s2){
        if(s2.classList && (s2.classList.contains('cv-block')||s2.classList.contains('who-rule')||s2.classList.contains('who-stats'))){ stop=s2; break; }
        s2=s2.nextElementSibling;
      }
      var p=document.createElement('div'); p.className='acc-panel';
      var inn=document.createElement('div'); inn.className='acc-inner';
      p.appendChild(inn); h.parentNode.insertBefore(p, start);
      var cur=start;
      while(cur && cur!==stop){ var nx=cur.nextElementSibling; inn.appendChild(cur); cur=nx; }
      addToggle(h, p, h.textContent.trim(), true);
    });
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
