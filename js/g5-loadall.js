/* تحميل كل صور المعرض مع السكرول بدل ما تستنى فتح الأكورديون */
(function(){
  function load(img){ if(img && !img.getAttribute('src') && img.getAttribute('data-src')) img.src=img.getAttribute('data-src'); }
  function init(){
    var imgs=[].slice.call(document.querySelectorAll('img[data-src]'));
    if(!imgs.length) return;
    if('IntersectionObserver' in window){
      var io=new IntersectionObserver(function(es){
        es.forEach(function(e){ if(e.isIntersecting){ load(e.target); io.unobserve(e.target); } });
      },{rootMargin:'600px 0px'});
      imgs.forEach(function(i){ io.observe(i); });
    } else { imgs.forEach(load); }
    document.addEventListener('toggle',function(e){
      var d=e.target;
      if(d&&d.open&&d.querySelectorAll){ d.querySelectorAll('img[data-src]').forEach(load); }
    },true);
    window.addEventListener('load',function(){ setTimeout(function(){ imgs.forEach(load); },1200); });
  }
  if(document.readyState!=='loading') init(); else document.addEventListener('DOMContentLoaded',init);
})();
