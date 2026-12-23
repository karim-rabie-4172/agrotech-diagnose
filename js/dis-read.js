/* أجروتك — تقسيم نص الأعراض في كروت الأمراض لسطور مقروءة */
(function(){
  'use strict';

  function sectionBg(){
    var sec=document.querySelector('#all-amrad');
    if(!sec||sec.getAttribute('data-bg')==='1') return;
    var img=document.querySelector('.aghero-bg img')||document.querySelector('.aghero img');
    if(!img) return;
    var src=img.currentSrc||img.getAttribute('src')||'';
    if(!src) return;
    sec.setAttribute('data-bg','1');
    sec.style.setProperty('background-image','url("'+src+'")','important');
    sec.style.setProperty('background-size','cover','important');
    sec.style.setProperty('background-position','center','important');
    sec.style.setProperty('background-repeat','no-repeat','important');
    sec.style.setProperty('background-attachment','fixed','important');
    if(!sec.querySelector('.dis-bg-shade')){
      var ov=document.createElement('div'); ov.className='dis-bg-shade'; sec.insertBefore(ov,sec.firstChild);
    }
  }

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
    }
  }
  function all(){run();sectionBg();}
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',all); else all();
  setTimeout(all,1200); setTimeout(all,3000);
})();
