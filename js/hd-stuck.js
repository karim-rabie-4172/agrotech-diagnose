/* يخلي الهيدر يبقى معتم/بلور بعد ما المستخدم ينزل */
(function(){
  var top=document.querySelector('.shell-top'); if(!top) return;
  function upd(){ if(window.scrollY>40) top.classList.add('is-stuck'); else top.classList.remove('is-stuck'); }
  window.addEventListener('scroll',upd,{passive:true}); upd();
})();
