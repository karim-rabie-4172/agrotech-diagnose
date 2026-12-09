/* adds the approved Arabic name of each active ingredient under the English one */
(function(){
  var MAP=null, missing={};
  function norm(s){ return s.toLowerCase().replace(/[0-9.]+%/g,'').replace(/\s+/g,' ').trim(); }
  function arFor(part){
    var k=norm(part);
    if(MAP && MAP[k] && MAP[k].length) return MAP[k][0];
    return null;
  }
  function render(cell){
    if(!cell || cell.dataset.arDone) return;
    if(cell.closest && cell.closest('.act-en')) return;
    if(cell.classList && cell.classList.contains('act-en')) return;
    var en=cell.textContent.trim();
    if(!en || en.indexOf('%')<0 && !/[A-Za-z]/.test(en)) return;
    var parts=en.split(/\s*\+\s*/), out=[];
    parts.forEach(function(p){
      var a=arFor(p);
      if(a) out.push(a); else { var k=norm(p); if(k) missing[k]=1; }
    });
    if(!out.length) return;
    var span=document.createElement('span');
    span.className='act-ar';
    span.textContent=out.join(' + ');
    var enSpan=document.createElement('span');
    enSpan.className='act-en';
    while(cell.firstChild){ enSpan.appendChild(cell.firstChild); }
    cell.appendChild(span);
    cell.appendChild(enSpan);
    cell.dataset.arDone='1';
  }
  function scan(){
    var sel='td[data-l="المادة الفعالة"], .p-act, .prod-act';
    var list=document.querySelectorAll(sel);
    for(var i=0;i<list.length;i++) render(list[i]);
  }
  function init(){
    fetch('data/actives-ar.json',{cache:'force-cache'}).then(function(r){return r.json()}).then(function(j){
      MAP=j; scan();
      window.__actMissing=Object.keys(missing);
      if(window.MutationObserver){
        var busy=false;
        new MutationObserver(function(){
          if(busy) return; busy=true;
          setTimeout(function(){ busy=false; scan(); window.__actMissing=Object.keys(missing); },120);
        }).observe(document.body,{childList:true,subtree:true});
      }
    }).catch(function(){});
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
