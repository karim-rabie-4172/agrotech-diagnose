/* أجروتك — تقسيم نص الأعراض في كروت الأمراض لسطور مقروءة */
(function(){
  'use strict';
  function run(){
    var rows=document.querySelectorAll('.ct-rows .ct-body');
    for(var i=0;i<rows.length;i++){
      var body=rows[i];
      if(body.getAttribute('data-dis')==='1') continue;
      var ps=body.querySelectorAll('p');
      for(var j=0;j<ps.length;j++){
        var p=ps[j];
        if(p.className && p.className.indexOf('am-src')>-1) continue;
        var t=(p.textContent||'').trim();
        if(t.length<45 || t.indexOf('،')<0) continue;
        var parts=t.split('،').map(function(x){return x.trim()}).filter(function(x){return x.length>1});
        if(parts.length<2) continue;
        var ul=document.createElement('ul'); ul.className='dis-lines';
        for(var k=0;k<parts.length;k++){ var li=document.createElement('li'); li.textContent=parts[k]; ul.appendChild(li); }
        p.parentNode.replaceChild(ul,p);
        break;
      }
      body.setAttribute('data-dis','1');
      var p=body.parentElement;
      while(p && p!==document.body){ if(p.classList && (p.classList.contains('sp-card')||p.classList.contains('t-fold'))) p.classList.add('dis-glass'); p=p.parentElement; }
    }
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',run); else run();
  setTimeout(run,1200); setTimeout(run,3000);
})();
