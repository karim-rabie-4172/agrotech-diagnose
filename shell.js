/* shell: قياس ارتفاع الهيدر + تحويله لزجاج غامق مع النزول */
(function(){
  var el=document.querySelector('.shell-top');
  if(!el) return;
  var root=document.documentElement;
  function moveOut(){
    // بعض الصفحات القديمة بتحقن أدوات جوه الهيدر — ننقلها لتدفق الصفحة تحت الهيدر
    [].slice.call(el.children).forEach(function(c){
      if(!c.classList || !(c.classList.contains('hd') || c.classList.contains('bar'))){ el.parentNode.insertBefore(c, el.nextSibling); }
    });
  }
  moveOut();
  function measure(){
    var fixed = getComputedStyle(el).position === 'fixed';
    if(el.classList.contains('no-hero')){
      document.body.style.paddingTop = fixed ? el.offsetHeight+'px' : '0px';
    }
    root.style.setProperty('--shellH', el.offsetHeight+'px');
    root.style.setProperty('--shellH-neg', '-'+el.offsetHeight+'px');
  }
  function stuck(){ el.classList.toggle('is-stuck', (window.scrollY||window.pageYOffset||0) > 24); }
  var hasHero = !!document.querySelector('.v2-hero,.ir-hero,.cd-hero');
  if(!hasHero){
    el.classList.add('no-hero');
    document.body.style.paddingTop = el.offsetHeight + 'px';
  }
  moveOut(); measure(); stuck();
  window.addEventListener('resize', measure);
  window.addEventListener('load', function(){ moveOut(); measure(); });
  window.addEventListener('scroll', function(){ if(!el.classList.contains('no-hero')) stuck(); }, {passive:true});
})();
