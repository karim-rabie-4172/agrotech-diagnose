/* «تصفّح بالمحصول» — ٣ سيكشنات مقفولة (خضر / فاكهة / محاصيل حقلية) تحت الهيرو */
(function(){
  if(document.getElementById('ct-sec')) return;
  var hero=document.querySelector('.page-hero');
  if(!hero) return;
  var isCrops=/crops\.html$/.test(location.pathname);
  if(!isCrops) return;
  if(/crop\.html$/.test(location.pathname)) return;
  var css=''
   +'#ct-sec{padding:22px 0 6px;background:#f7f5ee;border-bottom:1px solid rgba(11,46,34,.07)}'
   +'#ct-sec .ct-wrap{max-width:1080px;margin:0 auto;padding:0 16px}'
   +'#ct-sec h2{font-size:17px;color:#0b2e22;margin:0 0 4px}'
   +'#ct-sec p.ct-sub{margin:0 0 12px;font-size:12.5px;color:#5c6f63;line-height:1.7}'
   +'#ct-secs{display:flex;flex-direction:column;gap:9px}'
   +'.ct-box{border:1px solid #d8e4da;border-radius:14px;background:#fff;overflow:hidden;box-shadow:0 2px 8px rgba(15,81,50,.05)}'
   +'.ct-head{width:100%;display:flex;align-items:center;gap:10px;justify-content:space-between;padding:14px 14px;background:#0b2e22;color:#fff;border:0;font:inherit;font-size:15px;font-weight:800;cursor:pointer;text-align:right}'
   +'.ct-head .ct-nm{flex:1;text-shadow:0 1px 5px rgba(0,0,0,.72),0 0 3px rgba(0,0,0,.55)}'
   +'.ct-head .ct-cnt{font-size:12px;font-weight:600;background:rgba(255,255,255,.16);border-radius:999px;padding:3px 10px}'
   +'.ct-head .ct-ar{transition:transform .18s ease;font-size:12px;opacity:.9}'
   +'.ct-box.open .ct-head .ct-ar{transform:rotate(180deg)}'
   +'.ct-body{padding:10px 10px 12px;border-top:1px solid #e3ece5}'
   +'.ct-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(148px,1fr));gap:10px}'
   +'.ct-tile{display:block;padding:0;overflow:hidden;background:#0b2e22;border:1px solid rgba(246,242,230,.28);border-radius:14px;text-decoration:none;color:#f8f6ef;text-align:center;box-shadow:0 2px 8px rgba(15,81,50,.14)}'
   +'.ct-tile b{display:block;font-size:13.5px;line-height:1.35;font-weight:800;color:#fff;padding:7px 6px 1px;text-shadow:0 1px 4px rgba(0,0,0,.6)}'
   +'.ct-tile span{display:block;font-size:11px;color:#cfe0d4;padding:0 6px 8px}'
   +'.ct-tile:active{transform:scale(.97)}'
   +'.ct-img{width:100%;height:112px;border-radius:14px 14px 0 0;object-fit:cover;object-position:center;display:block;margin:0;background:#12382a}'
   +'.ct-ico{width:25px;height:25px;flex:0 0 auto;color:#f0d79a}'
   +'.ct-more{display:inline-block;margin-top:10px;font-size:12.5px;color:#12513a;font-weight:700;text-decoration:none}'
   +'.ct-head{background-image:linear-gradient(90deg,rgba(8,34,24,.24),rgba(8,34,24,.14)),var(--cth);background-size:cover;background-position:center}'
   +'.ct-img{width:46px;height:46px;border-radius:12px;object-fit:cover;display:block;margin-bottom:5px;background:#eef4ef}';
  var st=document.createElement('style'); st.textContent=css; document.head.appendChild(st);

  function jget(u){return fetch(u,{cache:'no-store'}).then(function(r){if(!r.ok)throw 0;return r.json()});}
  function jget2(u){return jget(u).catch(function(){return new Promise(function(res){setTimeout(res,600)}).then(function(){return jget(u+(u.indexOf('?')>-1?'&':'?')+'r='+Date.now())})}).catch(function(){return jget('/agrotech-diagnose/'+u.replace(/^\/+/, ''))});}
  Promise.all([
    jget2('data/crops.json?v=514').catch(function(){return []}),
    jget2('data/crop-counts.json?v=514').catch(function(){return {}})
  ]).then(function(res){
    var crops=res[0]||[], counts=res[1]||{};
    if(!crops.length) return;
    var SECS=[['veg','الخضر'],['fruit','الفاكهة'],['field','المحاصيل الحقلية']];
    var ICON={"veg": "<svg class=\"ct-ico\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.7\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><circle cx=\"12\" cy=\"14\" r=\"6.2\"/><path d=\"M12 7.8V5.2\"/><path d=\"M9.3 6.5 12 7.9l2.7-1.4\"/></svg>", "fruit": "<svg class=\"ct-ico\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.7\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"M12 7.2V4.4\"/><circle cx=\"12\" cy=\"10\" r=\"2.5\"/><circle cx=\"9.3\" cy=\"14.2\" r=\"2.5\"/><circle cx=\"14.7\" cy=\"14.2\" r=\"2.5\"/><circle cx=\"12\" cy=\"18.4\" r=\"2.5\"/></svg>", "field": "<svg class=\"ct-ico\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.7\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"M12 21V7\"/><path d=\"M12 9c-2.2 0-3.4-1.3-3.4-3.4C10.8 5.6 12 6.9 12 9z\"/><path d=\"M12 9c2.2 0 3.4-1.3 3.4-3.4C13.2 5.6 12 6.9 12 9z\"/><path d=\"M12 14c-2.2 0-3.4-1.3-3.4-3.4C10.8 10.6 12 11.9 12 14z\"/><path d=\"M12 14c2.2 0 3.4-1.3 3.4-3.4C13.2 10.6 12 11.9 12 14z\"/><path d=\"M12 19c-2.2 0-3.4-1.3-3.4-3.4C10.8 15.6 12 16.9 12 19z\"/><path d=\"M12 19c2.2 0 3.4-1.3 3.4-3.4C13.2 15.6 12 16.9 12 19z\"/></svg>"};
    var sec=document.createElement('section'); sec.id='ct-sec';
    sec.innerHTML='<div class="ct-wrap"><h2>تصفّح بالمحصول</h2>'
      +'<p class="ct-sub">افتح القسم اللي محتاجه — تلاقي أمراض وآفات المحصول وبرنامج المكافحة والمستحضرات المسجّلة عليه بالمعدلات.</p>'
      +'<div id="crop-chips"></div><div id="ct-secs"></div>'
      +'<a class="ct-more" href="library.html">المكتبة كاملة — كل الملفات والجداول ←</a></div>';
    if(isCrops){
      [].forEach.call(document.querySelectorAll('.library-page .crop-grid'), function(e){ e.parentNode.removeChild(e); });
      [].forEach.call(document.querySelectorAll('.library-page h2'), function(e){ e.parentNode.removeChild(e); });
    }
    hero.insertAdjacentElement('afterend', sec);
    var host=sec.querySelector('#ct-secs');
    function nOf(c){ return (counts[c.key]||{}).n||0; }
    host.innerHTML=SECS.map(function(s){
      var list=crops.filter(function(c){ return (c.section||'veg')===s[0] })
        .sort(function(a,b){ return nOf(b)-nOf(a) || String(a.name).localeCompare(String(b.name),'ar') });
      var tiles=list.map(function(c){
        var n=nOf(c);
        var pdf=c.guidePdf||'';
        var cnt='';
        (c.cardData||[]).forEach(function(d){ if(!cnt && d.pdf===pdf && d.count) cnt=d.count; });
        var acts=pdf
          ? '<div class="acc-acts"><a class="acc-b" href="'+pdf+'" target="_blank" rel="noopener">عرض PDF</a>'
            + '<a class="acc-b acc-dl" href="'+pdf+'" download>تحميل PDF'+(cnt?' · '+cnt:'')+'</a></div>'
          : '<p class="acc-none">ملف PDF غير متوفر</p>';
        return '<div class="acc-row" data-k="'+c.key+'"><button type="button" class="acc-btn" aria-expanded="false">'
          + '<span class="acc-name">'+c.name+(n?' <i class="acc-n">'+n+' مستحضر</i>':'')+'</span><i class="acc-ico" aria-hidden="true"></i></button>'
          + '<div class="acc-panel" hidden>'
          + '<img class="acc-img" src="images/heroes/'+encodeURIComponent(c.key)+'.jpg" alt="'+c.name+'" loading="lazy" decoding="async" onerror="this.remove()">'
          + '<p class="acc-desc">'+(c.intro||'')+'</p>'+acts
          + '<a class="acc-page" href="crop.html?c='+encodeURIComponent(c.key)+'">صفحة المحصول كاملة (الحشائش والأمراض والمستحضرات)</a>'
          + '</div></div>';
      }).join('');
      var HIMG={"veg":"tomato","fruit":"citrus","field":"wheat"};
      return '<div class="ct-box" data-s="'+s[0]+'" style="--cth:url(\'images/heroes/'+HIMG[s[0]]+'.jpg\')">'
        +'<button type="button" class="ct-head" aria-expanded="false">'+(ICON[s[0]]||'')+'<span class="ct-nm">'+s[1]+'</span><span class="ct-cnt">'+list.length+' محصول</span><span class="ct-ar">▼</span></button>'
        +'<div class="ct-body" hidden><div class="acc-list">'+tiles+'</div></div>'
        +'</div>';
    }).join('');
    var firstBox=host.querySelector('.ct-box');
    if(firstBox){ firstBox.classList.add('open'); var fb=firstBox.querySelector('.ct-body'); if(fb) fb.hidden=false; var fh=firstBox.querySelector('.ct-head'); if(fh) fh.setAttribute('aria-expanded','true'); }
    [].forEach.call(host.querySelectorAll('.ct-box'),function(box){
      var head=box.querySelector('.ct-head'), body=box.querySelector('.ct-body');
      head.addEventListener('click',function(){
        var open=box.classList.toggle('open');
        body.hidden=!open;
        head.setAttribute('aria-expanded',open?'true':'false');
      });
    });
    /* أكورديون المحصول جوه كل قسم */
    [].forEach.call(host.querySelectorAll('.acc-row'),function(r){
      var b=r.querySelector('.acc-btn'), p=r.querySelector('.acc-panel');
      if(!b||!p) return;
      b.addEventListener('click',function(){
        var open=r.classList.toggle('open');
        b.setAttribute('aria-expanded',open?'true':'false');
        p.hidden=!open;
      });
    });
    /* أزرار التصنيف */
    var bar=document.getElementById('crop-chips');
    if(bar){
      var CIT=/citrus|orange|lemon|mandarin|tangerine|grapefruit|kumquat|برتقال|ليمون|يوسفي|موالح|نارنج|جريب/i;
      var OPTS=[['all','القسم كله'],['veg','الخضر'],['fruit','الفاكهة'],['citrus','الموالح'],['field','المحاصيل الحقلية']];
      bar.innerHTML=OPTS.map(function(o,i){ return '<button type="button" data-f="'+o[0]+'" aria-pressed="'+(i===0?'true':'false')+'">'+o[1]+'</button>'; }).join('');
      function apply(k,btn){
        [].forEach.call(bar.querySelectorAll('button'),function(x){ x.setAttribute('aria-pressed', x===btn?'true':'false'); });
        var opened=0;
        [].forEach.call(host.querySelectorAll('.ct-box'),function(box){
          var s2=box.getAttribute('data-s');
          var show = (k==='all') || (k===s2) || (k==='citrus' && s2==='fruit');
          box.classList.toggle('cf-hide',!show);
          var vis=0;
          [].forEach.call(box.querySelectorAll('.acc-row'),function(r){
            var hit = (k!=='citrus') || CIT.test(r.textContent||'');
            r.classList.toggle('cf-hide',!hit);
            if(!hit) return;
            vis++;
          });
          var cnt=box.querySelector('.ct-cnt');
          if(cnt){
            if(!cnt.getAttribute('data-full')) cnt.setAttribute('data-full',cnt.textContent);
            cnt.textContent = (k==='all') ? cnt.getAttribute('data-full') : (vis+' محصول');
          }
          var body=box.querySelector('.ct-body'), head=box.querySelector('.ct-head');
          var wantOpen = show && (k!=='all' ? true : opened===0);
          if(show && wantOpen) opened++;
          if(body&&head){
            box.classList.toggle('open',!!wantOpen);
            body.hidden=!wantOpen;
            head.setAttribute('aria-expanded',wantOpen?'true':'false');
          }
        });
      }
      [].forEach.call(bar.querySelectorAll('button'),function(b){
        b.addEventListener('click',function(){ apply(b.getAttribute('data-f'),b); });
      });
    }
  }).catch(function(){});
})();
