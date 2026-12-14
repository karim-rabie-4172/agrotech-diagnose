/* shell: قياس ارتفاع الهيدر + تحويله لزجاج غامق مع النزول */
(function(){
  var el=document.querySelector('.shell-top');
  if(!el) return;
  var root=document.documentElement;
  function measure(){
    root.style.setProperty('--shellH', el.offsetHeight+'px');
    root.style.setProperty('--shellH-neg', '-'+el.offsetHeight+'px');
  }
  function stuck(){ el.classList.toggle('is-stuck', (window.scrollY||window.pageYOffset||0) > 24); }
  measure(); stuck();
  window.addEventListener('resize', measure);
  window.addEventListener('load', measure);
  window.addEventListener('scroll', stuck, {passive:true});
})();
