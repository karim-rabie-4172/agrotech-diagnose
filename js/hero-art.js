/* hero-art: صورة هيرو سليمة لكل صفحة عندها صورة مناسبة — غير كده يفضل التدرّج الأخضر */
(function(){
  var MAP={
    'crop-tomato.html':'tomato',
    'crop-grape.html':'grape',
    'crop-apple.html':'apple',
    'crop-banana.html':'banana',
    'crop-datepalm.html':'datepalm',
    'crop-olive.html':'olive',
    'crop-melon-watermelon.html':'watermelon'
  };
  var page=(location.pathname.split('/').pop()||'').toLowerCase();
  var art=MAP[page]; if(!art) return;
  var hero=document.querySelector('.page-hero'); if(!hero) return;
  hero.style.backgroundImage="linear-gradient(180deg,rgba(6,26,19,.62) 0%,rgba(6,26,19,.34) 42%,rgba(6,26,19,.93) 100%),url('images/heroes/"+art+".jpg')";
  hero.style.backgroundSize='cover';
  hero.style.backgroundPosition='center';
  hero.style.backgroundRepeat='no-repeat';
})();
