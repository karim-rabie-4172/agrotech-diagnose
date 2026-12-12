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

/* أدوات المحصول: كارت آخر صفحة المحصول يوصّل لبرنامج التسميد والتقويم الموسمي وتقويم الرش */
(function(){
  if(window.__agroCropTools) return; window.__agroCropTools=1;
  var m=/\/crop-([a-z0-9-]+)\.html$/.exec(location.pathname);
  if(!m) return;
  var key=m[1];
  function boot(){
    if(document.querySelector('.crop-tools')) return;
    var host=document.querySelector('footer')||null;
    if(!host||!host.parentNode) return;
    var box=document.createElement('section');
    box.className='crop-tools';
    box.style.cssText='max-width:1000px;margin:26px auto 10px;padding:0 16px;font-family:Cairo,system-ui,Tahoma,sans-serif';
    var item='display:inline-block;text-decoration:none;font-weight:900;font-size:14.5px;padding:11px 18px;border-radius:999px;margin:0 0 8px 8px;border:1.5px solid rgba(11,46,34,.18)';
    box.innerHTML='<div style="border:1.5px solid rgba(11,46,34,.14);border-radius:16px;background:#fffdf6;padding:14px 16px">'
      +'<b style="display:block;font-size:17px;font-weight:900;color:#0b2e22;margin-bottom:10px">أدوات المحصول</b>'
      +'<a href="fert.html?c='+key+'" style="'+item+';background:#0b2e22;color:#f7f3e6;border-color:#0b2e22">برنامج التسميد</a>'
      +'<a href="season.html" style="'+item+';background:#fff;color:#0b2e22">التقويم الموسمي — الشهر ده</a>'
      +'<a href="calendar.html" style="'+item+';background:#fff;color:#0b2e22">تقويم الرش</a>'
      +'<a href="biocontrol.html" style="'+item+';background:#fff;color:#0b2e22">المكافحة الحيوية</a>'
      +'<a href="library.html" style="'+item+';background:#fff;color:#0b2e22">المكتبة والأدلة</a>'
      +'<span style="display:block;font-size:12px;font-weight:700;color:#5c6b62;margin-top:4px">أرقام التسميد من نشرات الإرشاد الزراعي المنشورة في المكتبة — واللي مش موجود في النشرة مكتوب «غير مذكور».</span>'
      +'</div>';
    host.parentNode.insertBefore(box,host);
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',boot); else boot();
})();

/* ===== فيديوهات المحصول: قسم «فيديوهات عن المحصول ده» في آخر صفحة المحصول =====
   بيقرا data/videos.json (بيانات الحلقات) و data/video-crops.json (ربط الحلقة بالمحصول).
   لو مفيش حلقة مربوطة بالمحصول ده القسم مش بيظهر خالص — مفيش قسم فاضي ولا كارت وهمي. */
(function(){
  if(window.__agroCropVideos) return; window.__agroCropVideos=1;
  var m=/\/crop-([a-z0-9-]+)\.html$/.exec(location.pathname);
  if(!m) return;
  var key=m[1];
  function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
  function mmss(s){var t=Math.round(Number(s)||0),mm=Math.floor(t/60),x=t%60;return mm+':'+(x<10?'0':'')+x}
  function cropName(){
    var h=document.querySelector('.t-head h1, .page-hero h1, h1');
    if(h&&h.textContent.trim()) return h.textContent.trim().split(/[—|(]/)[0].trim();
    return (document.title||'').split(/[—|]/)[0].trim();
  }
  function css(){
    if(document.getElementById('cv-css')) return;
    var st=document.createElement('style'); st.id='cv-css';
    st.textContent=''
      +'.crop-videos .cv-h{display:flex;align-items:center;gap:10px;font-size:clamp(20px,4.4vw,26px);font-weight:900;color:var(--t-dark,#0b2e22);margin:0 0 6px;line-height:1.35}'
      +'.crop-videos .cv-h .num{flex:0 0 auto;width:34px;height:34px;border-radius:11px;background:var(--t-red,#0b2e22);color:#fff;display:inline-flex;align-items:center;justify-content:center;font-size:16px;font-weight:900}'
      +'.crop-videos .cv-lead{font-size:14.5px;font-weight:700;color:var(--t-muted,#5c6b62);margin:0 0 14px}'
      +'.cv-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:12px}'
      +'.cv-card{display:block;background:#fff;border:1.5px solid #dcd7c6;border-radius:16px;overflow:hidden;text-decoration:none;color:inherit}'
      +'.cv-card:hover{border-color:var(--t-red,#0b2e22)}'
      +'.cv-shot{position:relative;display:block;background:#0b2e22;line-height:0}'
      +'.cv-shot img{width:100%;height:auto;aspect-ratio:16/9;object-fit:cover;display:block}'
      +'.cv-play{position:absolute;inset:0;display:flex;align-items:center;justify-content:center}'
      +'.cv-play i{width:42px;height:42px;border-radius:50%;background:rgba(11,46,34,.8);color:#fff;display:flex;align-items:center;justify-content:center;font-style:normal;font-size:14px;padding-right:3px;box-sizing:border-box}'
      +'.cv-dur{position:absolute;bottom:6px;left:6px;background:rgba(11,46,34,.85);color:#fff;font-size:11px;font-weight:700;padding:2px 7px;border-radius:6px;line-height:1.6}'
      +'.cv-body{display:block;padding:10px 12px 12px}'
      +'.cv-body b{display:block;font-size:14.5px;font-weight:900;color:#0b2e22;line-height:1.5}'
      +'.cv-desc{display:block;font-size:12px;color:#5c7266;line-height:1.75;margin-top:3px}'
      +'.cv-cat{display:inline-block;margin-top:7px;background:var(--t-cream,#eef4ef);border:1px solid rgba(11,46,34,.14);border-radius:999px;padding:2px 9px;font-size:11px;font-weight:800;color:var(--t-dark,#0b2e22)}'
      +'.cv-all{margin:14px 0 0;font-size:13.5px;font-weight:900}'
      +'.cv-all a{color:var(--t-red,#0b2e22);text-decoration:none}';
    document.head.appendChild(st);
  }
  function countLabel(n){
    if(n===1) return 'حلقة واحدة قصيرة';
    if(n===2) return 'حلقتين قصيرتين';
    if(n<=10) return n+' حلقات قصيرة';
    return n+' حلقة قصيرة';
  }
  function build(videos){
    var host=document.querySelector('footer');
    if(!host||!host.parentNode) return;
    var shown=videos.slice(0,6);
    var cards=shown.map(function(v){
      return '<a class="cv-card" href="videos.html?v='+encodeURIComponent(v.id)+'">'
        +'<span class="cv-shot"><img src="'+esc(v.poster)+'" alt="'+esc(v.title)+'" width="320" height="180" loading="lazy" decoding="async">'
        +'<span class="cv-play"><i>▶</i></span><span class="cv-dur">'+mmss(v.dur)+'</span></span>'
        +'<span class="cv-body"><b>'+esc(v.title)+'</b><span class="cv-desc">'+esc(v.desc)+'</span>'
        +'<span class="cv-cat">'+esc(v.cat||'حلقة')+'</span></span></a>';
    }).join('');
    var name=cropName();
    var sec=document.createElement('section');
    sec.className='t-sec crop-videos';
    sec.innerHTML='<div class="w">'
      +'<div class="cv-h"><span class="num">▶</span> فيديوهات عن المحصول ده</div>'
      +'<p class="cv-lead">'+countLabel(videos.length)+' عن آفات وأمراض '+(name?esc(name):'المحصول ده')+' — من حلقات اجرو تيك.</p>'
      +'<div class="cv-grid">'+cards+'</div>'
      +'<p class="cv-all"><a href="videos.html">كل الفيديوهات ←</a></p>'
      +'</div>';
    css();
    host.parentNode.insertBefore(sec,host);
  }
  function boot(){
    if(document.querySelector('.crop-videos')) return;
    fetch('data/videos.json?v=1',{cache:'no-store'})
      .then(function(r){ if(!r.ok) throw 0; return r.json() })
      .then(function(d){
        return fetch('data/video-crops.json?v=1',{cache:'no-store'})
          .then(function(r){ if(!r.ok) throw 0; return r.json() })
          .then(function(map){
            var mm=(map&&map.map)||{}, ids=[];
            Object.keys(mm).forEach(function(id){ if((mm[id]||[]).indexOf(key)>-1) ids.push(id) });
            if(!ids.length) return;                       /* مفيش حلقة للمحصول ده — القسم مخفي */
            var byId={}; (d.videos||[]).forEach(function(v){ byId[v.id]=v });
            var list=ids.map(function(id){ return byId[id] }).filter(Boolean)
                       .sort(function(a,b){ return (a.n||0)-(b.n||0) });
            if(!list.length) return;                      /* الحلقة مش موجودة في البيانات — منعرضش حاجة ناقصة */
            build(list);
          });
      })
      .catch(function(){});
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',boot); else boot();
})();

/* ===== لينك «الفيديوهات» في هيدر وفوتر صفحة المحصول =====
   صفحات المحاصيل بتتبني من أكتر من قالب، فبعض النسخ بتطلع من غير اللينك.
   الكود ده بيضمنه موجود في الهيدر والفوتر لو الصفحة نفسها مش حاطّاه. */
(function(){
  if(window.__agroCropVideoLink) return; window.__agroCropVideoLink=1;
  if(!/\/crop-[a-z0-9-]+\.html$/.test(location.pathname)) return;
  function boot(){
    var nav=document.querySelector('header .t-nav')||document.querySelector('header nav');
    if(nav && !nav.querySelector('a[href*="videos.html"]')){
      var a=document.createElement('a'); a.href='videos.html'; a.textContent='الفيديوهات';
      nav.appendChild(a);
    }
    var f=document.querySelector('footer');
    if(f && !f.querySelector('a[href*="videos.html"]')){
      var box=f.querySelector('.w')||f.querySelector('.wrap')||f;
      var b=document.createElement('a'); b.href='videos.html'; b.textContent='الفيديوهات';
      box.appendChild(document.createTextNode(' · '));
      box.appendChild(b);
    }
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',boot); else boot();
})();
