/* تبديل الهيدر: الشرائط التلاتة تاخد مكان درجة الحرارة في السطر العلوي على الشمال،
   ودرجة الحرارة تنزل مكان الشرائط في سطر تحت. */
(function(){
  if(window.__hgSwap) return; window.__hgSwap=1;
  var MQ=window.matchMedia('(max-width:760px)');
  function go(){
    var bar=document.querySelector('header.hg .hg-bar')||document.querySelector('.hg-bar');
    if(!bar) return;
    var tools=bar.querySelector('.hg-tools'); if(!tools) return;
    var pc=document.querySelector('.pro-chips'); if(pc&&pc.parentNode) pc.parentNode.removeChild(pc);
    var dirs=bar.querySelector('.hg-dirs');
    if(!dirs){
      dirs=document.createElement('div');
      dirs.className='hg-dirs';
      dirs.setAttribute('aria-label','الأقسام الرئيسية');
      dirs.innerHTML='<a href="crops-pro.html">دليل المحاصيل</a><a href="amrad-pro.html">الأمراض والآفات</a><a class="gold" href="library-pro.html">النسخة الاحترافية</a>';
    }
    var logo=bar.querySelector('.hg-logo');
    var sub=bar.querySelector('.hg-sub');
    if(!sub){ sub=document.createElement('div'); sub.className='hg-sub'; }
    var temp=tools.querySelector('.hg-temp');
    if(MQ.matches){
      if(logo&&logo.parentNode!==sub) sub.appendChild(logo);
    }else if(logo&&logo.parentNode!==bar){ bar.insertBefore(logo,bar.firstChild); }
    if(tools.parentNode!==sub) sub.appendChild(tools);
    if(temp&&temp.parentNode!==sub) sub.appendChild(temp);
    if(sub.parentNode!==bar) bar.appendChild(sub);
    if(dirs.parentNode!==bar) bar.appendChild(dirs);
    var hg=document.querySelector('header.hg');
    if(hg) document.documentElement.style.setProperty('--ats-top',Math.round(hg.getBoundingClientRect().bottom)+'px');
  }
  function boot(){ go(); setTimeout(go,150); setTimeout(go,600); }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',boot); else boot();
  window.addEventListener('load',boot);
  window.addEventListener('resize',function(){ go(); });
})();
