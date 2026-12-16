/* شرايط سريعة: الأعداء الطبيعية · الصوتيات · الفيديوهات — drawer بينزلق من اليمين */
(function(){
  if(window.__qdInit) return; window.__qdInit=1;
  var IC={
    enemies:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M12 20c-4 0-7-2.6-7-6.5C5 8 8.5 5 12 4c3.5 1 7 4 7 9.5 0 3.9-3 6.5-7 6.5z"/><path d="M12 20V9"/></svg>',
    audio:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M4 10v4h3l4 3V7l-4 3H4z"/><path d="M16 9.5a4 4 0 0 1 0 5"/></svg>',
    video:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="6" width="12" height="12" rx="2"/><path d="m15 12 6-3.5v11L15 12z"/></svg>'
  };
  var V=(document.currentScript&&/v=(\d+)/.exec(document.currentScript.src)||[])[1]||'';
  function q(s){return (V?s+(s.indexOf('?')>-1?'&':'?')+'v='+V:s)}
  var TABS=[
    {id:'enemies',t:'الأعداء الطبيعية',href:'enemies.html',icon:IC.enemies,html:'<p>دليل الأعداء الطبيعية اللي بتساعد في المكافحة، وصفحة المكافحة الحيوية.</p>'
      +'<a class="qd-link" href="'+q('enemies.html')+'">دليل الأعداء الطبيعية<span>المفترسات والمتطفلات وطريقة استخدامها</span></a>'
      +'<a class="qd-link" href="'+q('biocontrol.html')+'">المكافحة الحيوية<span>البدائل الحيوية للمبيدات الكيميائية</span></a>'},
    {id:'audio',t:'الصوتيات',href:'audio.html',icon:IC.audio,html:'<p>ملاحظات صوتية قصيرة تسمعها في الحقل.</p>'
      +'<a class="qd-link" href="'+q('audio.html')+'">الملاحظات الصوتية<span>مكتبة الصوت</span></a>'
      +'<a class="qd-link" href="'+q('audio-notes.html')+'">تفريغ الملاحظات<span>نص كل ملاحظة</span></a>'},
    {id:'video',t:'الفيديوهات',href:'videos.html',icon:IC.video,html:'<p>حلقات فيديو من إنتاج اجرو تيك جروب.</p><div id="qd-vids"><a class="qd-link" href="'+q('videos.html')+'">كل الحلقات</a></div>'}
  ];
  // qd-groups: البنود الـ12 اللي كانت في شريط الهيدر اتوزّعت على الشرايط التلاتة
  var QG={
    enemies:[['weeds.html','الحشائش'],['reports.html','البلاغات'],['myfarm.html','مزرعتي'],['rotation.html','الدورة الزراعية']],
    audio:[['audio.html','الصوتيات'],['quiz.html','امتحن نفسك'],['today.html','النهاردة']],
    video:[['videos.html','الفيديوهات'],['banned.html','الممنوعات'],['sources.html','المراجع'],['about.html','CV']]
  };
  function grp(id){
    var list=QG[id]||[];
    if(!list.length) return '';
    return '<div class="qd-q"><span class="qd-qt">كل الأدوات</span>'
      +list.map(function(x){ return '<a class="qd-chip" href="'+q(x[0])+'">'+x[1]+'</a>'; }).join('')
      +'</div>';
  }
  var bar=document.createElement('div'); bar.className='qd-bar';
  var back=document.createElement('div'); back.className='qd-back';
  var panel=document.createElement('div'); panel.className='qd-panel';
  panel.innerHTML='<div class="qd-head"><b id="qd-title"></b><button class="qd-x" type="button" aria-label="قفل">×</button></div><div class="qd-body" id="qd-body"></div>';
  TABS.forEach(function(t){
    var a=document.createElement('a'); a.className='qd-btn'; a.href=q(t.href||'index.html');
    a.setAttribute('aria-label',t.t); a.style.textDecoration='none'; a.style.color='inherit';
    a.innerHTML=t.icon+'<span>'+t.t+'</span>';
    bar.appendChild(a);
  });
  function open(t,btn){
    document.getElementById('qd-title').textContent=t.t;
    document.getElementById('qd-body').innerHTML=t.html+grp(t.id);
    panel.classList.add('on'); back.classList.add('on');
    document.querySelectorAll('.qd-btn').forEach(function(x){x.setAttribute('aria-expanded','false')});
    if(btn) btn.setAttribute('aria-expanded','true');
    if(t.id==='video') fillVideos();
  }
  function fillVideos(){
    var box=document.getElementById('qd-vids'); if(!box) return;
    fetch(q('data/videos.json')).then(function(r){return r.json()}).then(function(d){
      var vs=(d.videos||[]).slice(0,6);
      if(!vs.length){ box.innerHTML='<p>غير متوفر في البيانات</p>'; return; }
      box.innerHTML=vs.map(function(v){
        return '<a class="qd-link" href="'+q('videos.html')+'#'+v.id+'">'+v.title+'<span>'+(v.cat||'')+'</span></a>';
      }).join('')+'<a class="qd-all" href="'+q('videos.html')+'">كل الحلقات ←</a>';
    }).catch(function(){ box.innerHTML='<p>غير متوفر في البيانات</p>'; });
  }
  function close(){ panel.classList.remove('on'); back.classList.remove('on');
    document.querySelectorAll('.qd-btn').forEach(function(x){x.setAttribute('aria-expanded','false')}); }
  panel.querySelector('.qd-x').addEventListener('click',close);
  back.addEventListener('click',close);
  document.addEventListener('keydown',function(e){ if(e.key==='Escape') close(); });
  function mount(){
    var h=document.querySelector('.ph-hero')||document.querySelector('.page-hero')||document.querySelector('header');
    if(h && h.parentNode){ h.parentNode.insertBefore(bar,h.nextSibling); } else { document.body.insertBefore(bar, document.body.firstChild); }
    document.body.appendChild(back); document.body.appendChild(panel);
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',mount); else mount();
})();
