import re

f = '/downloads/agrotech-repo/myfarm.html'
s = open(f, encoding='utf-8').read()
if 'tg-link' in s:
    print('already there')
    raise SystemExit

block = '''
  <div class="group-head" style="margin-top:22px"><h3>اربط مزرعتي بتليجرام</h3><span class="group-count" id="tg-state">مش مربوط</span></div>
  <div class="calc-card" style="font-size:13px;line-height:1.95">
    اربط محاصيلك ببوت أجرو تيك على تليجرام، فيبعتلك تنبيه الشهر وتوصيات المكافحة لمحاصيلك انت بس.
    <ol style="margin:10px 0;padding-inline-start:20px">
      <li>دوس «اعمل كود ربط».</li>
      <li>افتح بوت أجرو تيك في تليجرام وابعتله الكود زي ما هو.</li>
      <li>البوت هيرد عليك إن محاصيلك اتسجلت — والكود بيستخدم مرة واحدة.</li>
    </ol>
    <p style="margin:10px 0 6px"><button type="button" class="btn btn-gold" id="tg-link">اعمل كود ربط</button>
    <button type="button" class="btn-link" id="tg-clear">إلغاء الكود</button></p>
    <p id="tg-code" style="font:700 22px/1.6 Cairo,system-ui,sans-serif;letter-spacing:2px;color:#0b2e22;margin:6px 0"></p>
    <p class="calc-disclaimer" id="tg-out">محاصيلك بتتبعت للبوت كأسماء محاصيل بس — مفيش اسم ولا رقم تليفون ولا إيميل.</p>
  </div>
'''
# حط البلوك قبل آخر </section> قبل الفوتر
i = s.find('<footer>')
j = s.rfind('</section>', 0, i)
s = s[:j] + block + s[j:]

script = '''
<script>
(function(){
  var API='https://agrotech-bot.netlify.app/link';
  var K='agrotech.tg.link';
  var btn=document.getElementById('tg-link'), clr=document.getElementById('tg-clear'),
      codeEl=document.getElementById('tg-code'), out=document.getElementById('tg-out'),
      state=document.getElementById('tg-state');
  if(!btn) return;
  function say(t,err){ out.textContent=t; out.style.color=err?'#b3261e':'#5b6b62'; }
  function crops(){
    try{ return JSON.parse(localStorage.getItem('agrotech.farm.v1')||'[]') }catch(e){ return [] }
  }
  function saved(){ try{ return JSON.parse(localStorage.getItem(K)||'null') }catch(e){ return null } }
  function paint(){
    var s=saved();
    if(s&&s.code){ codeEl.textContent=s.code; state.textContent='كود جاهز'; }
    else { codeEl.textContent=''; state.textContent='مش مربوط'; }
  }
  function make(){
    var cs=crops();
    if(!cs.length){ say('اختار محصول واحد على الأقل من فوق الأول، وبعدها اعمل الكود.',true); return }
    var chars='ABCDEFGHJKLMNPQRSTUVWXYZ23456789', code='';
    for(var i=0;i<6;i++) code+=chars.charAt(Math.floor(Math.random()*chars.length));
    btn.disabled=true; say('بيتم إنشاء الكود…');
    fetch(API,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({code:code,crops:cs})})
      .then(function(r){ return r.json().then(function(j){ if(!r.ok) throw new Error((j&&j.error)||'failed'); return j }) })
      .then(function(){
        try{ localStorage.setItem(K, JSON.stringify({code:code,at:Date.now()})) }catch(e){}
        paint();
        say('الكود جاهز. ابعت '+code+' للبوت في تليجرام على طول — الكود بيستخدم مرة واحدة.');
      })
      .catch(function(){ say('تعذر إنشاء الكود دلوقتي (السيرفر مش بيرد). جرّب تاني بعد شوية.',true) })
      .then(function(){ btn.disabled=false });
  }
  btn.addEventListener('click',make);
  clr.addEventListener('click',function(){
    try{ localStorage.removeItem(K) }catch(e){}
    paint(); say('اتلغى من جهازك. لو الكود اتبعت للبوت قبل كده، الربط بيفضل شغال عند البوت.');
  });
  paint();
})();
</script>
'''
s = s.replace('<script src="js/defs.js', script + '<script src="js/defs.js', 1)
open(f, 'w', encoding='utf-8').write(s)
print('patched myfarm.html')
