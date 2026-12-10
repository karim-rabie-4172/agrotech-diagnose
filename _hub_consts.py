SEC_TPL = '''<section class="pg-sec" id="c-{crop}">
<div class="pg-sectop"><h2>{nm}</h2><span class="pg-cnt">{n} صورة</span></div>
<input class="pg-search" type="search" placeholder="ابحث في {nm}…" aria-label="بحث">
<div class="pg-chips">{chips}</div>
<div class="pg-cards">{cards}</div>
<p class="pg-empty" hidden>مفيش نتايج مطابقة.</p>
</section>'''

HUB_JS = '''<script>
(function(){
 var secs=[].slice.call(document.querySelectorAll('.pg-sec'));
 var crops=[].slice.call(document.querySelectorAll('.pg-crop'));
 var grps=[].slice.call(document.querySelectorAll('.pg-group'));
 var rows=[].slice.call(document.querySelectorAll('.pg-crops'));
 function setG(g){
   rows.forEach(function(r){r.classList.toggle('on', r.getAttribute('data-g')===g);});
   grps.forEach(function(b){b.classList.toggle('on', b.getAttribute('data-g')===g);});
 }
 function showGroup(g,scroll){
   setG(g);
   secs.forEach(function(s){s.classList.remove('on');});
   crops.forEach(function(b){b.classList.remove('on');});
   if(history.replaceState){history.replaceState(null,'',g?('?g='+encodeURIComponent(g)):location.pathname);}
   if(scroll){var t=document.querySelector('.pg-crops[data-g="'+g+'"]'); if(t){window.scrollTo({top:t.getBoundingClientRect().top+window.pageYOffset-70,behavior:'smooth'});}}
 }
 function showCrop(c,scroll){
   secs.forEach(function(s){s.classList.toggle('on', s.id==='c-'+c);});
   crops.forEach(function(b){b.classList.toggle('on', b.getAttribute('data-crop')===c);});
   var g=null;
   crops.forEach(function(b){if(b.getAttribute('data-crop')===c){var r=b.closest('.pg-crops'); if(r)g=r.getAttribute('data-g');}});
   if(g)setG(g);
   if(history.replaceState){history.replaceState(null,'',(g?'?g='+encodeURIComponent(g)+'&':'?')+'c='+encodeURIComponent(c));}
   if(scroll){var t=document.getElementById('c-'+c); if(t){window.scrollTo({top:t.getBoundingClientRect().top+window.pageYOffset-70,behavior:'smooth'});}}
 }
 grps.forEach(function(b){b.addEventListener('click',function(){
   var g=b.getAttribute('data-g');
   if(b.classList.contains('on') && !document.querySelector('.pg-sec.on')){
     b.classList.remove('on'); rows.forEach(function(r){r.classList.remove('on');});
   } else { showGroup(g,true); }
 });});
 crops.forEach(function(b){b.addEventListener('click',function(){
   var c=b.getAttribute('data-crop');
   if(b.classList.contains('on')){b.classList.remove('on');secs.forEach(function(s){s.classList.remove('on')});}
   else{showCrop(c,true);}
 });});
 secs.forEach(function(sec){
   var q=sec.querySelector('.pg-search'), cards=[].slice.call(sec.querySelectorAll('.pg-card')), kf='';
   var chips=[].slice.call(sec.querySelectorAll('[data-kf]'));
   function filt(){
     var v=(q.value||'').trim(), n=0;
     cards.forEach(function(cd){
       var okT=!v || (cd.getAttribute('data-txt')||'').indexOf(v)>-1;
       var okK=!kf || cd.getAttribute('data-kind')===kf;
       var ok=okT&&okK; cd.hidden=!ok; if(ok)n++;
     });
     var e=sec.querySelector('.pg-empty'); if(e)e.hidden=(n>0);
   }
   if(q)q.addEventListener('input',filt);
   chips.forEach(function(ch){ch.addEventListener('click',function(){
     var k=ch.getAttribute('data-kf'); kf=(kf===k)?'':k;
     chips.forEach(function(x){x.classList.toggle('on', x.getAttribute('data-kf')===kf);}); filt();});});
 });
 var u=new URLSearchParams(location.search);
 var c=u.get('c'), g=u.get('g');
 if(c && document.getElementById('c-'+c)){showCrop(c,false);}
 else if(g){showGroup(g,false);}
 else {var first=grps[0]; if(first){showGroup(first.getAttribute('data-g'),false);}}
 var d=u.get('d');
 if(d && window.pgOpen){var card=document.getElementById('d-'+d); if(card){var p=card.closest('.pg-sec'); if(p){p.classList.add('on');} pgOpen(card);}}
})();
</script>'''


