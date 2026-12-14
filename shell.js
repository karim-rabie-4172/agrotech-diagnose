/* shell: قياس ارتفاع الهيدر + تحويله لزجاج غامق مع النزول */
(function(){
  var el=document.querySelector('.shell-top');
  if(!el) return;
  var root=document.documentElement;
  function measure(){
    if(!document.querySelector('.v2-hero,.ir-hero,.cd-hero')){ document.body.style.paddingTop = el.offsetHeight+'px'; }
    root.style.setProperty('--shellH', el.offsetHeight+'px');
    root.style.setProperty('--shellH-neg', '-'+el.offsetHeight+'px');
  }
  function stuck(){ el.classList.toggle('is-stuck', (window.scrollY||window.pageYOffset||0) > 24); }
  var hasHero = !!document.querySelector('.v2-hero,.ir-hero,.cd-hero');
  if(!hasHero){
    el.classList.add('no-hero');
    document.body.style.paddingTop = el.offsetHeight + 'px';
  }
  measure(); stuck();
  window.addEventListener('resize', measure);
  window.addEventListener('load', measure);
  window.addEventListener('scroll', function(){ if(!el.classList.contains('no-hero')) stuck(); }, {passive:true});
})();
