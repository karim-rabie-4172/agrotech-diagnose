/* مجموعة كيميائية اليوم: مجموعة واحدة لكل الزوار في نفس اليوم */
(function(){
  function dayKey(d){return d.getFullYear()+'-'+(d.getMonth()+1)+'-'+d.getDate();}
  function hash(s){var h=2166136261;for(var i=0;i<s.length;i++){h^=s.charCodeAt(i);h=Math.imul(h,16777619);}return h>>>0;}
  function riskClass(r){
    r=String(r||'');
    if(/مرتفع/.test(r)&&!/منخفض/.test(r))return 'gt-r-high';
    if(/متوسط/.test(r))return 'gt-r-mid';
    if(/منخفض/.test(r))return 'gt-r-low';
    return 'gt-r-unk';
  }
  function t(id,v){var e=document.getElementById(id);if(e)e.textContent=v;}
  function fill(list){
    var now=new Date();
    var g=list[hash('g'+dayKey(now))%list.length];
    t('gt-sys',g.sys); t('gt-code',g.code);
    var arEl=document.getElementById('gt-ar'), subEl=document.getElementById('gt-sub');
    var arFull=(g.ar||(g.sys+' '+g.code));
    var mm=arFull.match(/[A-Za-z][A-Za-z0-9\-\/+]{2,}(?:[ \u00a0][A-Za-z0-9][A-Za-z0-9\-\/+]*)*/);
    var head=arFull, sub='';
    if(mm&&mm[0].length>=3){
      var before=arFull.slice(0,mm.index).replace(/[\u2014\u2013-]\s*$/,'').trim();
      var after=arFull.slice(mm.index+mm[0].length).trim();
      var hm=before.split(/\s*[\u2014\u2013]\s*/);
      head=hm[0].trim();
      var desc=hm.slice(1).join(' — ').trim();
      sub=(desc?desc+' ':'')+mm[0]+(after?' ('+after+')':'');
    }
    function esc(x){return String(x).replace(/[&<>]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;'}[c];});}
    if(arEl)arEl.innerHTML=esc(head);
    if(subEl){
      subEl.innerHTML=esc(sub).replace(/([A-Za-z][A-Za-z0-9\-\/+]{2,}(?:[ \u00a0][A-Za-z0-9][A-Za-z0-9\-\/+]*)*)/g,function(x){return x.length>=3?'<span class="gt-term">'+x+'</span>':x;});
      if(!sub)subEl.style.display='none';
    }
    t('gt-en',g.en||'');
    t('gt-how',g.how||'');
    t('gt-name',(g.sys+' '+g.code)+' — '+(g.ar||''));
    var rk=document.getElementById('gt-risk');
    if(rk){rk.textContent='خطر مقاومة: '+g.risk;rk.className='gt-risk '+riskClass(g.risk);}
    var chips=document.getElementById('gt-chips'); if(chips){chips.innerHTML='';
      function chip(x){var s=document.createElement('span');s.className='gt-chip';s.textContent=x;chips.appendChild(s);}
      chip(g.sys+' '+g.code);
      if(g.crops)chip('محاصيل: '+g.crops.replace(/\.\.\.$/,''));
      (g.tg||[]).forEach(function(x){if(x)chip(x);});
    }
    t('tb-sys',g.sys); t('tb-code',g.code); t('tb-fam',g.fam||'—'); t('tb-risk',g.risk);
    t('tb-acts',(g.acts&&g.acts.length)?g.acts.join('، '):'—');
    t('tb-crops',g.crops?g.crops.replace(/\.\.\.$/,''):'—');
    var go=document.getElementById('gt-go'); if(go)go.href=g.link;
    try{document.title=(g.sys+' '+g.code)+' — مجموعة كيميائية اليوم | أجروتك جروب';}catch(e){}
  }
  function start(){fetch('data/group-today.json',{cache:'no-cache'}).then(function(r){return r.json();}).then(function(l){if(l&&l.length)fill(l);}).catch(function(){});}
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start);else start();
})();
