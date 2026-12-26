/* يخفي أزرار فلتر نوع المرض اللي عددها صفر — قاعدة كريم: مفيش أصفار على الشاشة */
(function(){
  function hide(){
    var bs=document.querySelectorAll('button[data-k]');
    for(var i=0;i<bs.length;i++){
      var b=bs[i], it=b.querySelector('i');
      if(!it) continue;
      var t=(it.textContent||'').trim();
      if(t==='0'||t==='٠'){ if(b.style.display!=='none') b.style.display='none'; }
      else if(b.style.display==='none'){ b.style.display=''; }
    }
  }
  if(document.readyState!=='loading') hide(); else document.addEventListener('DOMContentLoaded',hide);
  window.addEventListener('load',hide);
  [300,800,1500,3000,6000].forEach(function(t){setTimeout(hide,t)});
  document.addEventListener('click',function(){setTimeout(hide,150)},true);
})();
