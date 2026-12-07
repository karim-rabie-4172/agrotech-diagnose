#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يبني today.html — «حالة مزرعتي النهاردة»: طقس + مواعيد + تحذير مقاومة + بلاغات قريبة + تصدير CSV."""
import json, re, html, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V = re.search(r"var V='(\d+)'", open(os.path.join(ROOT, 'js', 'defs.js'), encoding='utf-8').read()).group(1)
src = open(os.path.join(ROOT, 'crop.html'), encoding='utf-8').read()
HEAD = src[:src.index('<div class="page-hero">')]
FOOT = src[src.index('<footer>'):]
FOOT = re.sub(r'<script[^>]*>.*?</script>', '', FOOT, flags=re.S)
HEAD = re.sub(r'v=2\d\d', 'v=' + V, HEAD)
HEAD = re.sub(r'<title>.*?</title>', '<title>حالة مزرعتي النهاردة — طقس ومواعيد رش وبلاغات | أجرو تيك</title>', HEAD, count=1, flags=re.S)
HEAD = re.sub(r'<meta name="description" content="[^"]*">',
              '<meta name="description" content="صفحة واحدة لحالة مزرعتك النهاردة: طقس منطقتك وقرار الرش، مواعيد مكافحة محاصيلك الشهر ده، تحذير تكرار مجموعة المقاومة، وأقرب بلاغات إصابة لمحافظتك، وتصدير بيانات محاصيلك CSV.">',
              HEAD, count=1)
HEAD = re.sub(r'<link rel="canonical" href="[^"]*">',
              '<link rel="canonical" href="https://karim-rabie-4172.github.io/agrotech-diagnose/today.html">', HEAD, count=1)

body = '''
<div class="page-hero"><div class="wrap">
  <p class="kicker">حالة مزرعتي النهاردة</p>
  <h1>كل حاجة عن مزرعتك في صفحة واحدة</h1>
  <p>طقس منطقتك وقرار الرش، مواعيد المكافحة لمحاصيلك الشهر ده، تحذير لو نفس مجموعة المقاومة اتكررت، وأقرب بلاغات إصابة لمحافظتك — كله من بياناتك المحفوظة على جهازك.</p>
  <div class="crop-index"><a href="myfarm.html?v=__V__">اختار محاصيلك</a><a href="program.html?v=__V__">برنامج الرش</a><a href="reports.html?v=__V__">البلاغات</a><a href="spray-weather.html?v=__V__">الطقس والرش</a></div>
</div></div>
<section class="library-page"><div class="wrap">
  <div id="td-empty" class="calc-card" style="display:none;font-size:14px;line-height:2">
    لسه مختارتش محاصيل. روح لصفحة <a href="myfarm.html?v=__V__">مزرعتي</a> واختار محاصيلك مرة واحدة، وبعدها الصفحة دي هتبقى جاهزة كل يوم.
  </div>

  <div class="group-head"><h3>مواعيد محاصيلك الشهر ده</h3><span class="group-count" id="td-month">—</span></div>
  <div id="td-cal"></div>

  <div class="group-head" style="margin-top:22px"><h3>تحذير تكرار مجموعة المقاومة</h3><span class="group-count">من سجل رشاتك</span></div>
  <div id="td-res"></div>

  <div class="group-head" style="margin-top:22px"><h3>بلاغات إصابة قريبة منك</h3><span class="group-count" id="td-rep-count">—</span></div>
  <div id="td-rep"></div>

  <div class="group-head" style="margin-top:22px"><h3>تصدير بيانات محاصيلك</h3><span class="group-count">CSV / Excel</span></div>
  <div class="calc-card" style="font-size:13px;line-height:1.9">
    ملف CSV بكل صفوف المبيدات المسجلة على محاصيلك: المحصول، الآفة، المستحضر، المادة الفعالة، مجموعة المقاومة، المعدل، فترة الأمان، صفحة الكتاب.
    بيفتح في Excel بالعربي على طول (UTF-8).
    <p style="margin:10px 0 4px"><button type="button" class="btn btn-gold" id="td-csv">نزّل CSV لمحاصيلك</button></p>
    <p class="calc-disclaimer" id="td-csv-out">الملف بيتولّد من بيانات الموقع على جهازك — مفيش حاجة بتترفع لأي سيرفر.</p>
  </div>

  <p class="calc-disclaimer">كل الأرقام من ملفات بيانات الموقع (توصيات لجنة المبيدات 2025 وكتاب 2026). الخانة الفاضية معناها إن القيمة مش موجودة في البيانات، مش صفر.</p>
</div></section>
'''.replace('__V__', V)

script = r'''
<script>
(function(){
  var V='__V__';
  var M=['يناير','فبراير','مارس','أبريل','مايو','يونيو','يوليو','أغسطس','سبتمبر','أكتوبر','نوفمبر','ديسمبر'];
  function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
  function farm(){ try{ return JSON.parse(localStorage.getItem('agrotech.farm.v1')||'[]') }catch(e){ return [] } }
  function log(){ try{ return JSON.parse(localStorage.getItem('agrotech-spray-log-v1')||'[]') }catch(e){ return [] } }
  function place(){ try{ return JSON.parse(localStorage.getItem('agrotech.weather.place')||'null') }catch(e){ return null } }
  function lastRep(){ try{ return JSON.parse(localStorage.getItem('agrotech.report.last')||'{}')||{} }catch(e){ return {} } }
  var sel=farm();
  document.getElementById('td-empty').style.display = sel.length? 'none':'block';
  var now=new Date();
  document.getElementById('td-month').textContent=M[now.getMonth()]+' '+now.getFullYear();

  /* ===== مواعيد المكافحة ===== */
  fetch('data/calendar.json?v='+V).then(function(r){return r.json()}).then(function(d){
    var crops=d.crops||[], out=[];
    crops.forEach(function(c){
      var has=sel.indexOf(c.key)>-1 || sel.some(function(k){ return c.crop_ar && c.crop_ar.indexOf(k)>-1 });
      if(!has) return;
      var mm=(c.months||[])[now.getMonth()]||[];
      if(mm.length){
        out.push('<div class="sl-row" style="background:#fff;border:1px solid #e2e6e0;border-radius:12px;padding:10px 12px;margin-bottom:8px">'
          +'<b style="color:#0b2e22">'+esc(c.crop_ar)+'</b>'
          +'<div style="font-size:13px;line-height:1.9;margin-top:6px">'+mm.map(function(x){ return esc(x.pest)+(x.timing?' — <span style="color:#5b6b62">'+esc(String(x.timing).slice(0,120))+'</span>':'') }).join('<br>')+'</div></div>');
      } else {
        out.push('<div class="sl-row" style="background:#fff;border:1px solid #e2e6e0;border-radius:12px;padding:10px 12px;margin-bottom:8px">'
          +'<b style="color:#0b2e22">'+esc(c.crop_ar)+'</b><div style="font-size:12.5px;color:#5b6b62;margin-top:4px">مفيش آفة بتوقيت مسجل في الشهر ده</div></div>');
      }
    });
    document.getElementById('td-cal').innerHTML = out.length? out.join('') :
      '<p class="calc-out">التقويم فيه '+crops.length+' محصول. محاصيلك مش منهم، أو مفيش مواعيد مسجلة.</p>';
  }).catch(function(){ document.getElementById('td-cal').innerHTML='<p class="calc-out">تعذر جلب التقويم.</p>' });

  /* ===== تحذير المقاومة ===== */
  function renderRes(){
    var rows=log();
    if(!rows.length){ document.getElementById('td-res').innerHTML='<p class="calc-out">مفيش رشات مسجلة في سجل الرش. سجّل رشاتك في <a href="log.html?v='+V+'">سجل الرشات</a> عشان التحذير يشتغل.</p>'; return }
    fetch('data/active-groups.json?v='+V).then(function(r){return r.json()}).then(function(g){
      var canon=g.canonical||{}, by=g.by_active||{};
      function gkey(active){
        var parts=String(active||'').split(/\s*\+\s*/), out=[];
        parts.forEach(function(a){
          var k=a.replace(/\d+(\.\d+)?\s*%/g,'').trim().toLowerCase();
          var c=canon[k]||k, arr=by[c]||by[k]||[];
          if(arr.length) out.push(arr[0].committee+' '+arr[0].code);
        });
        return out[0]||'';
      }
      var counts={}, seq=[];
      rows.forEach(function(r){ var k=gkey(r.active||r.ingredient||''); if(!k) return; counts[k]=(counts[k]||0)+1; seq.push(k) });
      var msgs=[];
      var run=1;
      for(var i=1;i<seq.length;i++){ if(seq[i]===seq[i-1]){ run++ } else { run=1 } if(run===3) msgs.push('المجموعة <b>'+esc(seq[i])+'</b> اتكررت ٣ رشات ورا بعض في سجلك — بدّل بمجموعة بميكانيزم مختلف.'); }
      Object.keys(counts).forEach(function(k){ if(counts[k]>=3 && !msgs.some(function(m){return m.indexOf(esc(k))>-1})) msgs.push('المجموعة <b>'+esc(k)+'</b> استخدمتها '+counts[k]+' مرات في السجل.'); });
      document.getElementById('td-res').innerHTML = msgs.length
        ? '<div class="res-warn-box" style="background:#fff4e5;border:1px solid #f0c98a;border-radius:12px;padding:10px 12px;font-size:13px;line-height:1.9;color:#7a4b00">'+msgs.map(function(m){return '<p style="margin:4px 0">⚠ '+m+'</p>'}).join('')+'</div>'
        : '<div style="background:#eef7ee;border:1px solid #c8e2c8;border-radius:12px;padding:9px 12px;font-size:13px;color:#1d5c1d">مفيش مجموعة مقاومة اتكررت ٣ مرات في سجلك. كمل بالتبديل.</div>';
    }).catch(function(){ document.getElementById('td-res').innerHTML='<p class="calc-out">تعذر جلب مجموعات المقاومة.</p>' });
  }
  renderRes();

  /* ===== بلاغات قريبة ===== */
  function renderRep(){
    var gov=(lastRep().gov||'').trim() || (place()&&String(place().n||'').split(' — ')[0]) || '';
    var box=document.getElementById('td-rep'), cnt=document.getElementById('td-rep-count');
    box.innerHTML='<p class="calc-disclaimer">بجيب البلاغات…</p>';
    fetch('https://agrotech-bot.netlify.app/reports?limit=100',{cache:'no-store'})
      .then(function(r){ if(!r.ok) throw 0; return r.json() })
      .then(function(d){
        var all=d.reports||[];
        var mine=all.filter(function(x){ return gov && String(x.gov||'').indexOf(gov.split(' ')[0])>-1 });
        var list=(mine.length?mine:all).slice(0,6);
        cnt.textContent = gov ? (mine.length+ ' بلاغ في '+gov) : (all.length+' بلاغ');
        if(!list.length){ box.innerHTML='<p class="calc-out">مفيش بلاغات مسجلة لسه.</p>'; return }
        box.innerHTML='<div style="font-size:12.5px;color:#5b6b62;margin-bottom:8px">'+(mine.length? 'بلاغات في محافظتك':'مفيش بلاغ في محافظتك — دي آخر البلاغات في المحافظات التانية')+'</div>'
          + list.map(function(r){
              var hot = gov && String(r.gov||'').indexOf(gov.split(' ')[0])>-1;
              return '<div class="sl-row" style="background:'+(hot?'#fff4e5':'#fff')+';border:1px solid '+(hot?'#f0c98a':'#e2e6e0')+';border-radius:12px;padding:10px 12px;margin-bottom:8px">'
                +'<b style="color:#0b2e22">'+esc(r.crop)+'</b> — '+esc(r.issue)
                +'<div style="font-size:12px;color:#5b6b62;margin-top:4px">'+esc(r.gov)+(r.area?' / '+esc(r.area):'')+'</div></div>';
            }).join('');
      })
      .catch(function(){ cnt.textContent='—'; box.innerHTML='<p class="calc-out">تعذر جلب البلاغات دلوقتي. جرّب تحديث الصفحة بعد شوية.</p>' });
  }
  renderRep();

  /* ===== تصدير CSV ===== */
  document.getElementById('td-csv').addEventListener('click',function(){
    var out=document.getElementById('td-csv-out'), btn=this;
    if(!sel.length){ out.textContent='اختار محاصيلك الأول من صفحة مزرعتي.'; return }
    btn.disabled=true; out.textContent='بيتم تجهيز الملف…';
    Promise.all([
      fetch('data/library.json?v='+V).then(function(r){return r.json()}),
      fetch('data/book2026.json?v='+V).then(function(r){return r.json()}),
      fetch('data/crops.json?v='+V).then(function(r){return r.json()})
    ]).then(function(a){
      var lib=a[0], b26=(a[1]&&a[1].products)||[], crops=a[2];
      var names=sel.map(function(k){ var c=crops.filter(function(x){return x.key===k})[0]; return c?c.name:k });
      var rows=[['المحصول','الآفة/المرض','المستحضر','المادة الفعالة','المعدل','فترة الأمان (يوم)','صفحة الكتاب','المصدر']];
      lib.forEach(function(r){
        if(names.indexOf(r.crop)<0) return;
        var rate=(r.rate&&typeof r.rate==='object')?(r.rate.raw||''):(r.rate||'');
        rows.push([r.crop,r.pest,r.trade,r.active,rate,r.phi==null?'':r.phi,r.book_page||'','المكتبة']);
      });
      b26.forEach(function(p){ (p.crops||[]).forEach(function(c){
        if(names.indexOf(c.crop)<0) return;
        rows.push([c.crop,c.pest,p.trade,p.active,c.rate_calc||c.rate||'',(c.phi==null?'':c.phi),c.page||'','كتاب 2026']);
      }) });
      var csv='\ufeff'+rows.map(function(r){ return r.map(function(x){ var s=String(x==null?'':x); return /[",\n]/.test(s)? '"'+s.replace(/"/g,'""')+'"': s }).join(',') }).join('\r\n');
      var blob=new Blob([csv],{type:'text/csv;charset=utf-8'});
      var a=document.createElement('a');
      a.href=URL.createObjectURL(blob);
      a.download='agrotech-crops-'+new Date().toISOString().slice(0,10)+'.csv';
      document.body.appendChild(a); a.click(); a.remove();
      setTimeout(function(){ URL.revokeObjectURL(a.href) },4000);
      out.textContent='تم تنزيل الملف ('+(rows.length-1)+' صف) — بيفتح في Excel بالعربي على طول.';
      btn.disabled=false;
    }).catch(function(){ out.textContent='تعذر تجهيز الملف دلوقتي. جرّب تاني.'; btn.disabled=false });
  });
})();
</script>
'''.replace('__V__', V)

ld = {"@context": "https://schema.org", "@type": "WebPage",
      "name": "حالة مزرعتي النهاردة", "description": "طقس وقرار رش ومواعيد مكافحة وتحذير مقاومة وبلاغات قريبة وتصدير CSV",
      "url": "https://karim-rabie-4172.github.io/agrotech-diagnose/today.html", "inLanguage": "ar",
      "isPartOf": {"@type": "WebSite", "name": "أجرو تيك للتنمية الزراعية",
                   "url": "https://karim-rabie-4172.github.io/agrotech-diagnose/"}}
out = HEAD + body + script + '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>' \
      + '<script src="js/agro-weather.js?v=' + V + '" defer></script>' + FOOT
open(os.path.join(ROOT, 'today.html'), 'w', encoding='utf-8').write(out)
print('today.html', len(out), 'v', V)
