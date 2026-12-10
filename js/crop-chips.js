/* مربعات المحاصيل: أخضر غامق شفاف + صورة المحصول على كل مربع */
(function(){
  function keyOf(href){
    if(!href) return null;
    if(href.indexOf('#')>-1) return null;
    var m=/crop-([a-z0-9-]+)\.html/.exec(href); if(m) return m[1];
    var q=/[?&]c=([a-z0-9-]+)/.exec(href); if(q) return q[1];
    return null;
  }
  function apply(){
    var chips=document.querySelectorAll('a.crop-chip[href]:not([data-cc])');
    for(var i=0;i<chips.length;i++){
      var a=chips[i];
      a.setAttribute('data-cc','1');
      if(!a.parentNode||!a.parentNode.classList||!a.parentNode.classList.contains('crop-grid')) continue;
      var k=keyOf(a.getAttribute('href'));
      if(!k) continue;
      var im=document.createElement('img');
      im.className='cc-img'; im.alt='';  im.decoding='async';
      im.src='images/heroes/'+k+'.jpg';
      im.onerror=function(){
        var p=this.parentNode;
        if(p){p.classList.remove('has-img'); if(this.parentNode===p) p.removeChild(this);}
      };
      a.classList.add('has-img');
      a.insertBefore(im,a.firstChild);
    }
  }
  function boot(){
    apply();
    try{
      var mo=new MutationObserver(function(){apply()});
      mo.observe(document.body,{childList:true,subtree:true});
    }catch(e){}
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',boot);
  else boot();
})();
