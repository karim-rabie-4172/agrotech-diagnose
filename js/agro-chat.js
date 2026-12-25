/* مساعد اجروتيك جروب: شات جوه الموقع بيرد من بيانات الموقع نفسها (بدون سيرفر).
   المحصول -> الأعراض/المرض -> التشخيص المرجّح + المبيدات المسجلة بالمعدلات وفترة الأمان.
   المحادثة محفوظة على جهاز الزائر بس. */
(function(){
  if(window.__agroChat) return; window.__agroChat=true;
  var WA='https://wa.me/201101871185';
  var STORE_STATE='agrochat-state', STORE_LOG='agrochat-log';

  function norm(s){
    s=String(s==null?'':s);
    s=s.replace(/[\u064B-\u0652\u0670\u0640]/g,'');
    s=s.replace(/[أإآٱ]/g,'ا').replace(/ى/g,'ي').replace(/ة/g,'ه').replace(/ؤ/g,'و').replace(/ئ/g,'ي');
    s=s.replace(/[٠-٩]/g,function(d){return '٠١٢٣٤٥٦٧٨٩'.indexOf(d)});
    s=s.replace(/[^\w\u0621-\u064A0-9\s%\.]/g,' ');
    return s.replace(/\s+/g,' ').trim().toLowerCase();
  }
  function delAl(s){ return String(s||'').replace(/(^|\s)ال/g,'$1'); }
  function toks(s){ return norm(s).split(' ').filter(function(w){ return w.length>1 }); }
  function esc(s){ return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]}) }

  function scoreStr(q, cand){
    var a=norm(q), b=norm(cand), da=delAl(a), db=delAl(b);
    if(!b) return 99;
    if(a===b||da===db) return 0;
    if(b.indexOf(a)===0||db.indexOf(da)===0) return 1;
    if(b.indexOf(a)>-1||db.indexOf(da)>-1) return 2;
    var tq=toks(q);
    if(tq.length && tq.every(function(w){ return db.indexOf(w)>-1 })) return 3;
    if(tq.length && tq.every(function(w){ return toks(cand).some(function(c){ return c.indexOf(w)===0||w.indexOf(c)===0 }) })) return 4;
    return 99;
  }

  var D={pests:[], crops:[], products:[], fert:{}, ready:false, promise:null};
  function loadData(){
    if(D.ready) return Promise.resolve(D);
    if(D.promise) return D.promise;   /* نفس الوعد — عشان مايتكررش التحميل ولا النداء */
    var files=['data/products.json','data/crops.json','data/disease-images.json','data/extra-pests.json','data/gallery.json','data/fertilization.json'];
    D.promise=Promise.all(files.map(function(f){
      return fetch(f).then(function(r){ return r.json() }).catch(function(){ return null });
    })).then(function(res){
      var prods=res[0]||{}, crops=res[1]||[], dis=res[2]||[], extra=res[3]||[], gal=res[4]||[], fert=res[5]||{};
      D.fert={}; [].concat((fert&&fert.crops)||[]).forEach(function(c){ if(c&&c.crop_ar) D.fert[norm(c.crop_ar)]=c });
      D.products=(prods.products||[]).map(function(p){
        return {trade:p.trade, active:p.active, active_ar:p.active_ar, form:p.form, crops:p.crops||[], crop_names:p.crop_names||[]};
      });
      D.crops=crops.map(function(c){ return {key:c.key, name:c.name} });
      var idx={};
      function add(name, o){
        var k=norm(name); if(!k) return;
        if(!idx[k]) idx[k]={name:name, aliases:[], type:o.type||'', crops:[], img:o.img||'', symptoms:[], file:o.file||''};
        var e=idx[k];
        var al=o.alias; if(al){ [].concat(al).forEach(function(a){ if(a) e.aliases.push(String(a)) }) }
        if(o.type && !e.type) e.type=o.type;
        if(o.img && !e.img) e.img=o.img;
        if(o.file && !e.file) e.file=o.file;
        [].concat(o.crops||[]).forEach(function(c){ if(c && e.crops.indexOf(c)<0) e.crops.push(c) });
        [].concat(o.symptoms||[]).forEach(function(s){ if(s && e.symptoms.indexOf(s)<0) e.symptoms.push(String(s)) });
      }
      dis.forEach(function(d){ add(d.disease,{alias:(d.aliases||[]).join(' '),crops:[d.crop],img:d.img,file:d.file}) });
      gal.forEach(function(g){ add(g.name,{type:g.type,crops:g.crops,img:g.img,file:g.file}) });
      extra.forEach(function(x){ add(x.name,{alias:(x.aliases||[]).join(' '),type:x.type,crops:x.crops,symptoms:x.symptoms}) });
      D.products.forEach(function(p){ p.crops.forEach(function(c){ if(c.pest) add(c.pest,{crops:[c.crop],type:c.pest_type}) }) });
      D.pests=Object.keys(idx).map(function(k){ return idx[k] });
      var cnt={};
      D.products.forEach(function(p){ p.crops.forEach(function(c){ cnt[c.crop]=(cnt[c.crop]||0)+1 }) });
      D.crops.forEach(function(c){ c.n=cnt[c.name]||0 });
      D.crops.sort(function(a,b){ return b.n-a.n });
      D.ready=true;
      return D;
    });
    return D.promise;
  }
  function productsFor(crop, pest){
    var out=[];
    D.products.forEach(function(p){
      p.crops.forEach(function(c){
        if(crop && norm(c.crop)!==norm(crop)) return;
        if(pest && norm(c.pest)!==norm(pest)) return;
        out.push({trade:p.trade, active:p.active, active_ar:p.active_ar, form:p.form, crop:c.crop, pest:c.pest,
                  rate:c.rate, phi:c.phi, page:c.page, file:c.file, pdf_page:c.pdf_page, crop_key:c.crop_key});
      });
    });
    return out;
  }
  function pestsForCrop(crop){
    var cnt={};
    productsFor(crop).forEach(function(r){ if(r.pest) cnt[r.pest]=(cnt[r.pest]||0)+1 });
    return Object.keys(cnt).sort(function(a,b){ return cnt[b]-cnt[a] });
  }
  function cropKey(name){
    var hit=D.crops.filter(function(c){ return norm(c.name)===norm(name) })[0];
    return hit?hit.key:'';
  }

  var S={step:'greet', crop:'', pest:'', shown:0, done:false, resume:false};
  try{ var sv=sessionStorage.getItem(STORE_STATE); if(sv) S=Object.assign(S,JSON.parse(sv)); }catch(e){}
  function save(){ try{ sessionStorage.setItem(STORE_STATE,JSON.stringify(S)); }catch(e){} }

  var root=document.createElement('div'); root.id='ac-root';
  var btn=document.createElement('button'); btn.id='ac-btn'; btn.type='button';
  btn.setAttribute('aria-label','مساعد اجروتيك جروب');
  btn.innerHTML='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12a8 8 0 0 1-8 8H7l-4 3v-6a8 8 0 0 1 8-8h2a8 8 0 0 1 8 3z"/><path d="M8.5 11.5h.01M12 11.5h.01M15.5 11.5h.01"/></svg>';
  var panel=document.createElement('section'); panel.id='ac-panel'; panel.hidden=true;
  panel.setAttribute('role','dialog'); panel.setAttribute('aria-label','مساعد اجروتيك جروب');
  panel.innerHTML=
    '<div class="ac-head"><div class="ac-title"><b>مساعد اجروتيك جروب</b><span>مساعد ذكي — يرد من مكتبة الموقع</span></div>'
    + '<button class="ac-close" type="button" aria-label="إغلاق">&times;</button></div>'
    + '<div class="ac-body" id="ac-body"></div>'
    + '<div class="ac-chips" id="ac-chips"></div>'
    + '<form class="ac-form" id="ac-form"><input id="ac-in" type="text" autocomplete="off" placeholder="اكتب سؤالك…" aria-label="رسالتك"><button type="submit" aria-label="إرسال">إرسال</button></form>'
    + '<p class="ac-note">المحادثة محفوظة على جهازك بس · المساعد الذكي بيرد من مكتبة الموقع، ومش تشخيص نهائي.</p>';
  root.appendChild(panel); root.appendChild(btn);
  document.body.appendChild(root);

  var style=document.createElement('style');
  style.textContent=''
  +'#ac-panel[hidden]{display:none!important}'
  +'#ac-btn{position:fixed;bottom:16px;right:16px;z-index:9000;width:56px;height:56px;border-radius:50%;border:0;background:#0b2e22;color:#fff;box-shadow:0 8px 22px rgba(11,46,34,.35);display:flex;align-items:center;justify-content:center;cursor:pointer}'
  +'#ac-btn svg{width:26px;height:26px}'
  +'#ac-panel{position:fixed;bottom:16px;right:16px;padding:0;margin:0;z-index:9001;width:min(380px,calc(100vw - 24px));max-height:min(78vh,640px);background:#fff;border:1px solid #d7e6d9;border-radius:18px;box-shadow:0 18px 50px rgba(11,46,34,.28);display:flex;flex-direction:column;overflow:hidden;font-family:inherit;direction:rtl;box-sizing:border-box}'
  +'.ac-head{display:flex;align-items:center;gap:8px;padding:12px 14px;background:#0b2e22;color:#fff}'
  +'.ac-title{display:flex;flex-direction:column;line-height:1.35;flex:1}'
  +'.ac-title b{font-size:14px}.ac-title span{font-size:11.5px;opacity:.8}'
  +'.ac-close{background:transparent;border:0;color:#fff;font-size:22px;line-height:1;cursor:pointer;padding:0 4px}'
  +'.ac-body{flex:1;overflow-y:auto;padding:12px;display:flex;flex-direction:column;gap:9px;background:#f7faf7}'
  +'.ac-msg{max-width:88%;padding:9px 12px;border-radius:14px;font-size:13px;line-height:1.75;white-space:pre-line;word-break:break-word}'
  +'.ac-bot{background:#fff;border:1px solid #e3ece5;color:#12291f;align-self:flex-start;border-radius:14px 14px 14px 4px}'
  +'.ac-me{background:#0b2e22;color:#fff;align-self:flex-end;border-radius:14px 14px 4px 14px}'
  +'.ac-card{background:#fff;border:1px solid #d7e6d9;border-radius:14px;padding:10px 12px;font-size:12.5px;line-height:1.8;color:#12291f;align-self:stretch}'
  +'.ac-card b{color:#0b2e22}'
  +'.ac-card img{width:100%;max-height:150px;object-fit:cover;border-radius:10px;margin-bottom:8px}'
  +'.ac-prod{border-top:1px dashed #e3ece5;padding-top:7px;margin-top:7px;font-size:12px;line-height:1.7}'
  +'.ac-prod .n{font-weight:700;color:#12513a}'
  +'.ac-prod .m{color:#5c6f63}'
  +'.ac-links{display:flex;flex-wrap:wrap;gap:6px;margin-top:9px}'
  +'.ac-links a{font-size:11.5px;text-decoration:none;border:1px solid #cfdccf;border-radius:999px;padding:4px 10px;color:#0b2e22;background:#f3f8f2}'
  +'.ac-links a.wa{background:#e7f7ee;border-color:#b6e2c8;color:#11663a;font-weight:700}'
  +'.ac-chips{display:flex;gap:6px;flex-wrap:wrap;padding:0 12px 8px;background:#f7faf7}'
  +'.ac-chips button{font-size:11.5px;border:1px solid #cfdccf;background:#fff;color:#0b2e22;border-radius:999px;padding:5px 11px;cursor:pointer}'
  +'.ac-form{display:flex;gap:6px;padding:8px 12px 4px;background:#f7faf7}'
  +'.ac-form input{flex:1;border:1px solid #cfdccf;border-radius:12px;padding:9px 12px;font-family:inherit;font-size:13px;background:#fff}'
  +'.ac-form button{border:0;background:#0b2e22;color:#fff;border-radius:12px;padding:0 14px;font-family:inherit;font-size:13px;cursor:pointer}'
  +'.ac-note{margin:0;padding:4px 12px 10px;font-size:10.5px;color:#6b7a6b;background:#f7faf7;text-align:center}'
  +'@media(max-width:420px){#ac-panel{bottom:0;right:0;left:0;width:100%;max-height:86vh;border-radius:16px 16px 0 0}}';
  document.head.appendChild(style);

  var body=document.getElementById('ac-body'), chipsEl=document.getElementById('ac-chips'),
      form=document.getElementById('ac-form'), input=document.getElementById('ac-in');

  function scrollDown(){ body.scrollTop=body.scrollHeight; }
  function logPush(who, html){
    try{
      var l=JSON.parse(localStorage.getItem(STORE_LOG)||'[]');
      l.push({w:who,t:html,d:Date.now()});
      if(l.length>80) l=l.slice(-80);
      localStorage.setItem(STORE_LOG,JSON.stringify(l));
    }catch(e){}
  }
  function bot(html, isCard){
    var d=document.createElement('div');
    d.className=isCard?'ac-card':'ac-msg ac-bot';
    d.innerHTML=html;
    body.appendChild(d); scrollDown(); logPush('bot', html); return d;
  }
  function me(text){
    var d=document.createElement('div'); d.className='ac-msg ac-me'; d.textContent=text;
    body.appendChild(d); scrollDown(); logPush('me', text);
  }
  function chips(list){
    chipsEl.innerHTML='';
    (list||[]).forEach(function(c){
      var b=document.createElement('button'); b.type='button'; b.textContent=c;
      chipsEl.appendChild(b);
    });
  }
  function links(list){
    return '<div class="ac-links">'+list.map(function(l){
      return '<a href="'+l[1]+'"'+(l[2]?' class="'+l[2]+'" target="_blank" rel="noopener"':'')+'>'+esc(l[0])+'</a>';
    }).join('')+'</div>';
  }

  function intentOf(t){
    var s=delAl(norm(t));
    if(/خلاص|شكرا|شكرًا|مشكور|تمام كده|كفايه|كفاية|مفيش/.test(s)) return 'done';
    if(/فتره الامان|فتره امان|الامان|phi|كم يوم/.test(s)) return 'phi';
    if(/ارش امتي|امتي ارش|وقت الرش|ميعاد الرش/.test(s)) return 'when';
    if(/وبعدين|بعد كده|اعمل ايه|ازاي اعالج|العلاج|المكافحه/.test(s)) return 'next';
    if(/مبيد تاني|مبيدات تانيه|بديل|بدايل|حاجه تانيه|اكتر/.test(s)) return 'more';
    if(/محصول تاني|محصول اخر|غير المحصول/.test(s)) return 'crop';
    if(/تسميد|سماد|اسمده|يوريا|نترات|فوسفات|بوتاسيوم|سلفات|ازوت|نيتروجين|npk/.test(s)) return 'fert';
    if(/جذور|جذر|تحت الارض|الشتله بتموت|موت البادرات|تعقد|عفن الجذر|تقصف الجذور|نيماتود/.test(s)) return 'root';
    if(/عندي مشكله|في مشكله|مشكله في|عايز اسال|محتاج مساعده|ابدا/.test(s)) return 'start';
    return '';
  }

  function askCrop(){
    S.step='crop'; S.pest=''; save();
    bot('أي محصول عندك فيه المشكلة؟ اختار من الأزرار أو اكتب الاسم.');
    chips(D.crops.slice(0,12).map(function(c){ return c.name }));
  }
  function askSymptom(){
    S.step='symptom'; save();
    bot('تمام — '+esc(S.crop)+'. اكتب الأعراض اللي شايفها (مثال: بقع بنية على الورق، دود في الثمر، اصفرار)، أو اسم المرض/الآفة لو عارفها.');
    var top=pestsForCrop(S.crop).slice(0,6);
    chips(top.length?top:['مش عارف — كلّم المهندس']);
  }
  function findPest(text){
    var best=[];
    if(!norm(text)) return best;
    var cropPests=pestsForCrop(S.crop);
    D.pests.forEach(function(p){
      if(S.crop && p.crops.length && p.crops.indexOf(S.crop)<0) return;
      var s=scoreStr(text,p.name);
      p.aliases.forEach(function(a){ a.split(/[،,\/]/).forEach(function(x){ var s2=scoreStr(text,x); if(s2<s) s=s2; }) });
      p.symptoms.forEach(function(sy){ var s3=scoreStr(text,sy); if(s3<2 && s>2) s=2; });
      if(s<99) best.push({p:p, s:s, known:cropPests.indexOf(p.name)>=0});
    });
    best.sort(function(a,b){ return a.s-b.s || (b.known?1:0)-(a.known?1:0) });
    return best;
  }
  function productsBlock(rows, from, n){
    var slice=rows.slice(from, from+n);
    if(!slice.length) return '<div class="ac-prod"><span class="m">مفيش مستحضر مسجّل على التركيبة دي في المكتبة — اسأل المهندس.</span></div>';
    return slice.map(function(r){
      return '<div class="ac-prod"><span class="n">'+esc(r.trade)+'</span>'
        + (r.active_ar||r.active?' — <span class="m">'+esc(r.active_ar||r.active)+'</span>':'')
        + '<br><span class="m">المعدل: '+esc(r.rate||'—')+' · أمان '+(r.phi!=null?r.phi+' يوم':'—')+(r.page?' · صفحة '+esc(r.page):'')+'</span></div>';
    }).join('');
  }
  function showResult(p){
    S.pest=p.name; S.step='result'; S.shown=5; save();
    var rows=productsFor(S.crop, p.name);
    var ck=cropKey(S.crop);
    var html=(p.img?'<img src="'+esc(p.img)+'" alt="'+esc(p.name)+'" loading="lazy">':'')
      + '<b>'+esc(p.name)+'</b>'+(p.type?' <span class="m">('+esc(p.type)+')</span>':'')
      + '<br><span class="m">المحصول: '+esc(S.crop)+' · '+rows.length+' مستحضر مسجّل</span>'
      + (p.symptoms.length?'<br><span class="m">من الأعراض: '+esc(p.symptoms.slice(0,3).join(' · '))+'</span>':'')
      + productsBlock(rows,0,5)
      + links([['صفحة المرض','diseases.html?q='+encodeURIComponent(p.name)],
               ['المحصول','crop.html?c='+encodeURIComponent(ck)],
               ['كل مستحضرات '+S.crop,'products.html?crop='+encodeURIComponent(ck)],
               ['بيانات الموقع','book2026.html?q='+encodeURIComponent(p.name)],
               ['كلّم المهندس',WA,'wa']]);
    bot(html,true);
    chips(rows.length>5?['مبيدات تانية','فترة الأمان كام','أرش إمتى','وبعدين','محصول تاني','خلاص']
                      :['فترة الأمان كام','أرش إمتى','وبعدين','محصول تاني','خلاص']);
  }
  /* نوع الإصابة من كلمات الأعراض — تصنيف نوع، مش تشخيص */
  var TYPE_WORDS=[
    ['فطريات',/بقع|عفن|تعفن|بياض|صدا|لفحه|ذبول|انثراكنوز|موت البادرات|تجعد|تقصف|لطخه/],
    ['حشرات',/دود|دوده|يرق|حشر|ذباب|ذبابه|نطاط|ثقب|تقرض|سوسه|نمل/],
    ['أكاروسات',/عنكبوت|اكاروس|نسيج|خيوط|حلم/],
    ['نيماتودا',/نيماتود|تعقد الجذور|جذور متورمه/],
    ['حشائش',/حشيش|عشب|حشائش/]
  ];
  function typeFromText(text){
    var t=delAl(norm(text));
    for(var i=0;i<TYPE_WORDS.length;i++){ if(TYPE_WORDS[i][1].test(t)) return TYPE_WORDS[i][0] }
    return '';
  }
  var TYPEMAP={'فطري':'فطريات','فطر':'فطريات','مرضي':'فطريات','فيروسي':'فطريات','بكتيريا':'فطريات',
               'حشري':'حشرات','حشرة':'حشرات','أكاروس':'أكاروسات','اكاروس':'أكاروسات','نيماتودا':'نيماتودا','حشائش':'حشائش'};
  function typeKey(t){ return TYPEMAP[String(t||'').trim()]||String(t||'').trim() }
  function candidatesOfType(type){
    var out=[];
    D.pests.forEach(function(p){
      if(typeKey(p.type)!==type) return;
      var n=productsFor(S.crop,p.name).length;
      if(!n) return;                       /* لازم يكون له مستحضر مسجّل على المحصول ده */
      out.push({n:p.name, c:n});
    });
    out.sort(function(a,b){ return b.c-a.c });
    return out;
  }
  function showFert(){
    var f=D.fert[norm(S.crop)];
    S.mode=''; save();
    if(!f){
      bot('مفيش جدول تسميد لـ'+esc(S.crop)+' في بيانات الموقع — مش هخترع أرقام. الجداول المتاحة: '+esc(Object.keys(D.fert).map(function(k){return D.fert[k].crop_ar}).slice(0,12).join('، '))+'.');
      bot(links([['صفحة التسميد','fert.html'],['كلّم المهندس',WA,'wa']]),true);
      return;
    }
    var rows=(f.program||[]).map(function(x){ return '<div class="ac-prod"><span class="n">'+esc(x.stage||'—')+'</span><br><span class="m">'+esc(x.treatment||'—')+'</span></div>' }).join('');
    var units='وحدات لكل فدان: آزوت '+(f.n_units_per_feddan!=null?f.n_units_per_feddan:'—')
      +' · فوسفور '+(f.p2o5_units_per_feddan!=null?f.p2o5_units_per_feddan:'—')
      +' · بوتاسيوم '+(f.k2o_units_per_feddan!=null?f.k2o_units_per_feddan:'—');
    bot('<b>تسميد '+esc(f.crop_ar)+'</b><br><span class="m">'+units+'</span>'+rows
      + (f.gaps&&f.gaps.length?'<div class="ac-prod"><span class="m">⚠ اللي مش مقروء من '+esc(f.gaps.slice(0,3).join(' · '))+'</span></div>':'')
      + '<div class="ac-prod"><span class="m">'+esc(f.source||'—')+(f.source_pages?' — صفحة '+esc(f.source_pages):'')+'</span></div>'
      + links([['صفحة التسميد','fert.html'],['كلّم المهندس',WA,'wa']]),true);
    chips(['أمراض','محصول تاني','خلاص']);
  }
  var ROOT_RE=/جذر|بادر|نيماتود|تعقد|ذبول|تقصف/;
  function rootCandidates(){
    var out=[];
    D.pests.forEach(function(p){
      if(!ROOT_RE.test(norm(p.name))) return;
      var n=productsFor(S.crop,p.name).length;
      if(n) out.push({name:p.name,n:n});
    });
    out.sort(function(a,b){ return b.n-a.n });
    return out;
  }
  function showRoots(){
    if(!S.crop){ S.mode='root'; save(); bot('إصابات الجذور والشتلات بتتشابه — قوللي المحصول الأول.'); askCrop(); return; }
    var c=rootCandidates();
    if(!c.length){
      bot('مفيش تشخيصات جذور مسجّلة على '+esc(S.crop)+' في بيانات الموقع. مش هخمّن — كلّم المهندس وصوّر الشتلة والجذور.');
      bot(links([['كلّم المهندس على واتساب',WA,'wa'],['صفحة الأمراض','diseases.html']]),true);
      return;
    }
    bot('<b>إصابات الجذور والشتلات المسجّلة على '+esc(S.crop)+'</b><br><span class="m">اضغط على الاسم اللي أقرب لحالتك:</span>'
      + c.slice(0,6).map(function(x){ return '<div class="ac-prod"><span class="n">'+esc(x.name)+'</span> — <span class="m">'+x.n+' مستحضر</span></div>' }).join(''),true);
    chips(c.slice(0,6).map(function(x){ return x.name }).concat(['كلّم المهندس']));
  }
  function noMatch(text){
    bot('مش لاقي مطابقة واضحة لكلامك في بيانات '+esc(S.crop)+'. مش هخمّن — يا تكتب اسم المرض/الآفة، يا إما تكلّم المهندس كريم على واتساب وابعتله صورة الورقة.');
    var ty=typeFromText(text);
    var cand=ty?candidatesOfType(ty).slice(0,6).map(function(x){ return x.n }) : findPest(text).slice(0,3).map(function(x){ return x.p.name });
    if(ty && cand.length){
      bot('الكلام اللي كتبته بيشبه مشاكل من نوع «'+esc(ty)+'». دي المسجّلة على '+esc(S.crop)+' — اضغط على الاسم اللي أقرب لحالتك:');
    }
    chips(cand.concat(['كلّم المهندس']).slice(0,7));
    bot(links([['كلّم المهندس على واتساب',WA,'wa'],['صفحة الأمراض','diseases.html']]),true);
  }


  /* ===== المساعد الذكي: إجابات من مكتبة الموقع عبر /api/chat ===== */
  var NO_ECHO = false;
  function fmt(t){
    var s = esc(t);
    s = s.replace(/\*\*([^*]+)\*\*/g, '<b>$1</b>');
    s = s.replace(/^\s*[-•]\s/gm, '• ');
    return s;
  }
  function aiSources(list){
    if(!list || !list.length) return '';
    return links(list.map(function(x){ return [x.t, x.u]; }));
  }
  function aiAsk(text){
    var wait = bot('بفكر…');
    var done = false;
    function clear(){ if(!done && wait && wait.parentNode) wait.parentNode.removeChild(wait); done = true; }
    var ctl = null, timer = null;
    try{ ctl = new AbortController(); timer = setTimeout(function(){ try{ ctl.abort(); }catch(e){} }, 25000); }catch(e){}
    var opt = { method:'POST', headers:{'content-type':'application/json'}, body: JSON.stringify({ q: text }) };
    if(ctl) opt.signal = ctl.signal;
    return fetch('/api/chat', opt).then(function(r){
        if(timer) clearTimeout(timer);
        return r.json();
      }).then(function(j){
        clear();
        if(!j || !j.ok || !j.answer) return false;
        bot(fmt(j.answer) + aiSources(j.sources), true);
        if(j.mode === 'ai') chips(['فترة الأمان كام','أرش إمتى','عندي مشكلة في محصول','محصول تاني']);
        else chips(['عندي مشكلة في محصول','أرش إمتى','المبيدات المسجّلة']);
        return true;
      }).catch(function(){
        if(timer) clearTimeout(timer);
        clear();
        return false;
      });
  }

  function handle(text){
    text=String(text||'').trim();
    if(!text) return;
    if(text==='كلّم المهندس'||text==='مش عارف — كلّم المهندس'){ window.open(WA,'_blank'); return; }
    if(!D.ready){ if(!NO_ECHO) me(text); bot('ثانية واحدة… بجهّز البيانات.'); loadData().then(function(){ handle(text); }); return; }
    if(!NO_ECHO) me(text);
    var it=intentOf(text);

    if(it==='done'){ S.step='greet'; S.done=true; save(); bot('تحت أمرك يا هندسة  لو احتجت حاجة تانية أنا هنا.'); chips(['عندي مشكلة في محصول','أرش إمتى؟']); return; }
    if(it==='start'||it==='crop'){ askCrop(); return; }
    if(it==='when'){
      bot('أفضل وقت للرش: بعد ما الندى يطير (الصبح بدري) أو قبل المغرب، بعيد عن الظهيرة. ماترشّش والرياح قوية، ولا قبل مطر، ولا على أرض رطبة زيادة.'
        +links([['إمتى ترش؟','when.html'],['حاسبة التنك','tank.html']]),true); return;
    }
    if(it==='phi'){
      var rows=S.pest?productsFor(S.crop,S.pest):[];
      if(rows.length){
        var phis=rows.slice(0,5).map(function(r){ return esc(r.trade)+': '+(r.phi!=null?r.phi+' يوم':'—') }).join(' · ');
        bot('فترة الأمان (PHI) = أقل مدة بين آخر رشة والحصاد:\n'+phis+links([['سجّل الرشة','log.html'],['إمتى ترش؟','when.html']]),true);
      } else if(S.crop){
        bot('فترة الأمان بتختلف من مستحضر لمستحضر. اختار المرض/الآفة الأول وأنا أطلعلك فترة أمان كل مستحضر مسجّل عليها في '+esc(S.crop)+'.');
        askSymptom();
      } else { bot('اختار المحصول الأول عشان أطلعلك فترة الأمان.'); askCrop(); }
      return;
    }
    if(it==='next'){
      bot('الخطوات:\n١) أكّد الإصابة: بص على الأعراض في صفحة المرض وصوّر الورقة.\n٢) اختار مستحضر من اللي فوق — الاسم التجاري والمادة الفعالة والمعدل.\n٣) احسب الكمية لتنكك من حاسبة التنك.\n٤) احترم فترة الأمان قبل الحصاد وسجّل الرشة.\n٥) لو الإصابة شديدة أو مش واضحة، كلّم المهندس قبل الرش.'
        +links([['حاسبة التنك','tank.html'],['سجّل الرشة','log.html'],['أخطاء الرش','mistakes.html']]),true); return;
    }
    if(it==='more'){
      var r2=S.pest?productsFor(S.crop,S.pest):[];
      if(r2.length>S.shown){ var from=S.shown; S.shown+=5; save(); bot('مستحضرات تانية على '+esc(S.pest)+':'+productsBlock(r2,from,5),true); }
      else bot('دي كل المستحضرات المسجّلة على '+esc(S.pest||'التركيبة دي')+' في المكتبة.');
      return;
    }

    if(it==='fert'){
      if(!S.crop){ S.mode='fert'; save(); bot('التسميد بيختلف من محصول لمحصول. أي محصول؟'); askCrop(); return; }
      showFert(); return;
    }
    if(it==='root'){ showRoots(); return; }

    if(!S.crop){
      var cm=null;
      D.crops.forEach(function(c){ var s=scoreStr(text,c.name); if(s<3 && (!cm||s<cm.s)) cm={c:c,s:s} });
      if(cm){ S.crop=cm.c.name; if(S.mode==='fert'){ S.mode=''; save(); showFert(); return; } askSymptom(); return; }
      bot('ماعرفتش المحصول من كلامك — اختار من الأزرار:');
      askCrop(); return;
    }
    if(S.step==='crop'){
      var cm2=null;
      D.crops.forEach(function(c){ var s=scoreStr(text,c.name); if(s<3 && (!cm2||s<cm2.s)) cm2={c:c,s:s} });
      if(cm2){ S.crop=cm2.c.name; askSymptom(); return; }
      if(!S.crop){
        bot('ماعرفتش المحصول من كلامك — اختار من الأزرار:');
        askCrop(); return;
      }
      S.step='symptom'; save();
    }

    var found=findPest(text);
    if(found.length && found[0].s<=3){ showResult(found[0].p); return; }
    if(found.length && found[0].s===4){
      bot('مش متأكد — أقرب حاجات في '+esc(S.crop)+':');
      chips(found.slice(0,3).map(function(x){ return x.p.name }).concat(['مش دي — كلّم المهندس']));
      return;
    }
    noMatch(text);
  }

  function resumeOrAsk(){
    S.resume=false; save();
    if(S.pest){ var f=findPest(S.pest); if(f.length){ showResult(f[0].p); return; } }
    askSymptom();
  }

  function open(){
    panel.hidden=false; btn.style.display='none';
    if(!body.childElementCount){
      bot('<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:-3px;margin-inline-end:6px"><path d="M12 21V9"/><path d="M12 12c0-4 3-7 7-7 0 4-3 7-7 7Z"/><path d="M12 16c0-4-3-7-7-7 0 4 3 7 7 7Z"/></svg>أهلاً، أنا مساعد اجروتيك جروب. قوللي المشكلة في محصولك، وأطلعلك التشخيص المرجّح والمبيدات المسجّلة بالمعدلات وفترة الأمان من بيانات الموقع.');
      if(S.crop && S.step!=='greet'){
        bot('كنا واقفين عند: '+esc(S.crop)+(S.pest?' — '+esc(S.pest):'')+'. تحب نكمل؟');
        chips(['نكمل','محصول تاني','خلاص']);
        S.resume=true;
      } else {
        chips(['عندي مشكلة في محصول','أرش إمتى؟','فترة الأمان','المبيدات المسجّلة']);
      }
    }
    loadData().catch(function(){ bot('مش قادر أحمّل البيانات دلوقتي. جرّب تحديث الصفحة.'); });
    if(window.matchMedia && window.matchMedia('(max-width: 700px)').matches) return;
    setTimeout(function(){ try{ input.focus({preventScroll:true}); }catch(e){ try{ input.focus(); }catch(e2){} } },120);
  }
  function close(){ panel.hidden=true; btn.style.display='flex'; }
  btn.addEventListener('click',open);
  panel.querySelector('.ac-close').addEventListener('click',close);
  form.addEventListener('submit',function(e){
    e.preventDefault();
    var v=input.value; input.value='';
    if(!v.trim()) return;
    if(S.resume && /نكمل/.test(v)){ me(v); resumeOrAsk(); return; }
    me(v);
    NO_ECHO = true;
    aiAsk(v).then(function(ok){
      NO_ECHO = false;
      if(!ok) handle(v);
    });
  });
  chipsEl.addEventListener('click',function(e){
    var b=e.target.closest('button'); if(!b) return;
    var t=b.textContent;
    if(S.resume && t==='نكمل'){ me(t); resumeOrAsk(); return; }
    handle(t);
  });
  /* وضع تجربة/سكرين: ?ac=رسالة;رسالة;رسالة يفتح الشات ويشغّل المحادثة */
  try{
    var acq=new URLSearchParams(location.search).get('ac');
    if(acq){ open(); loadData().then(function(){ acq.split(';').forEach(function(x){ if(x.trim()) handle(x.trim()) }) }); }
    var aiq=new URLSearchParams(location.search).get('ai');
    if(aiq){ open(); loadData().then(function(){
      var list=aiq.split(';'), i=0;
      function step(){
        if(i>=list.length) return;
        var t=list[i++].trim();
        if(!t){ step(); return; }
        me(t);
        aiAsk(t).then(function(){ setTimeout(step, 700); });
      }
      step();
    }); }
  }catch(e){}
})();
