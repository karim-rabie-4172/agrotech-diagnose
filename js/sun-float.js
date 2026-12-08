/* وضع الشمس: زرار عايم للصفحات اللي مفيهاش هيدر — نفس مفتاح الحفظ agrotech-read */
(function(){
  if(window.__agroSunFloat) return; window.__agroSunFloat=1;
  var K='agrotech-read';
  function get(){ try{ return localStorage.getItem(K)==='1' }catch(e){ return false } }
  function set(v){ try{ localStorage.setItem(K, v?'1':'0') }catch(e){} }
  var SVG='<svg viewBox="0 0 24 24" width="21" height="21" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4.1"/><path d="M12 2.6v2.5M12 18.9v2.5M2.6 12h2.5M18.9 12h2.5M5.1 5.1l1.8 1.8M17.1 17.1l1.8 1.8M18.9 5.1l-1.8 1.8M6.9 17.1l-1.8 1.8"/></svg>';
  function paint(b,on){
    b.style.background=on?'#c8a24a':'#fff';
    b.style.color=on?'#1b1405':'#155f45';
    b.style.borderColor=on?'#a8842f':'rgba(18,80,58,.25)';
    b.setAttribute('aria-pressed',on?'true':'false');
  }
  function build(){
    if(document.querySelector('.sun-float')) return;
    var st=document.createElement('style');
    st.textContent='body{padding-bottom:76px}';
    document.head.appendChild(st);
    var b=document.createElement('button');
    b.type='button'; b.className='sun-float';
    b.title='وضع الشمس — خط أكبر وتباين أعلى';
    b.setAttribute('aria-label','وضع الشمس — خط أكبر وتباين أعلى');
    b.style.cssText='position:fixed;right:12px;bottom:12px;z-index:70;width:46px;height:46px;border-radius:50%;border:1.5px solid rgba(18,80,58,.25);background:#fff;color:#155f45;display:grid;place-items:center;cursor:pointer;box-shadow:0 8px 20px -10px rgba(11,46,34,.8)';
    b.innerHTML=SVG;
    paint(b, document.body.classList.contains('read-mode'));
    b.addEventListener('click',function(){
      var on=!document.body.classList.contains('read-mode');
      document.body.classList.toggle('read-mode',on);
      set(on); paint(b,on);
    });
    document.body.appendChild(b);
  }
  function start(){
    if(get()) document.body.classList.add('read-mode');
    build();
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',start); else start();
})();
