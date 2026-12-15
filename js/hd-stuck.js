/* هيدر أجروتك: يقيس ارتفاعه الفعلي، يخلي الشفاف معتم مع الاسكرول، ويظبط الصفحات ذات الهيرو الفاتح */
(function(){
  var top=document.querySelector('.shell-top'); if(!top) return;
  function measure(){
    var h=Math.round(top.getBoundingClientRect().height);
    if(h>0) document.documentElement.style.setProperty('--hd-h', h+'px');
  }
  function upd(){ if(window.scrollY>40) top.classList.add('is-stuck'); else top.classList.remove('is-stuck'); }
  /* صفحات الهيرو الفاتح (page-hero) من غير صورة: الهيدر يبقى على شريط غامق */
  if(document.querySelector('.page-hero') && !document.querySelector('.ph-hero') && !document.querySelector('.t-hero')) document.body.classList.add('hd-dark');
  measure(); upd();
  window.addEventListener('scroll',upd,{passive:true});
  window.addEventListener('resize',measure);
  window.addEventListener('load',measure);
})();
