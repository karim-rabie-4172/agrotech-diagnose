/* محرك البحث الموحّد: تطبيع عربي/إنجليزي + مطابقة المواد الفعالة والأسماء التجارية
   من data/rates.json، وتوليد نتيجة على مستوى المادة نفسها. */
(function(){
  var cache={rates:null, ar:{}, ready:false, loading:null};

  function norm(s){
    return (s||'').toString()
      .replace(/[\u064B-\u0652\u0670\u0640]/g,'')
      .replace(/[\u0623\u0625\u0622\u0671]/g,'\u0627')
      .replace(/\u0649/g,'\u064A').replace(/\u0629/g,'\u0647')
      .replace(/\u0624/g,'\u0648').replace(/\u0626/g,'\u064A')
      .replace(/\s+/g,' ').toLowerCase().trim();
  }
  function squash(s){ return norm(s).replace(/[\s\-\/\u2013\u2014\.\,\%\u066a\(\)\[\]]+/g,''); }
  function baseKey(part){
    return norm((part||'').replace(/\d+(\.\d+)?\s*%/g,'')).replace(/[\(\)]/g,' ').replace(/\s+/g,' ').trim();
  }
  function arOf(active){
    var parts=[], all=[];
    (active||'').split('+').forEach(function(part){
      var v=cache.ar[baseKey(part)];
      if(v&&v.length){ parts.push(v[0]); v.forEach(function(a){ if(all.indexOf(a)<0) all.push(a); }); }
    });
    return {label:parts.join(' + '), all:all};
  }
  function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}

  /* ملفات البيانات اللي اتبنت فعلاً على الموقع (المفتاح = اسم الملف في بيانات البحث) */
  var FILE_MAP={
    'annex7.pdf':'annex7-10.pdf',
    'wd_soybean.pdf':'wd-soybean-1.pdf',
    'wd_bridges.pdf':'wd-bridges-1.pdf',
    'wd_turf.pdf':'wd-turf-1.pdf',
    'wd_tomato.pdf':'wd-tomato-6.pdf',
    'wd_sweetpotato.pdf':'wd-sweetpotato-3.pdf',
    'wd_sunflower.pdf':'wd-sunflower-1.pdf',
    'wd_sugarcane.pdf':'wd-sugarcane-2.pdf',
    'wd_seedmelon.pdf':'wd-seedmelon-1.pdf',
    'wd_rice.pdf':'wd-rice-12.pdf',
    'wd_potato.pdf':'wd-potato-7.pdf',
    'wd_peanut.pdf':'wd-peanut-6.pdf',
    'wd_pea.pdf':'wd-pea-1.pdf',
    'wd_orchard.pdf':'wd-orchard-7.pdf',
    'wd_onion.pdf':'wd-onion-4.pdf',
    'wd_grape.pdf':'wd-grape-4.pdf',
    'wd_garlic.pdf':'wd-garlic-3.pdf',
    'wd_flax.pdf':'wd-flax-1.pdf',
    'wd_faba.pdf':'wd-faba-1.pdf',
    'wd_eggplant.pdf':'wd-eggplant-2.pdf',
    'wd_cowpea.pdf':'wd-cowpea-1.pdf',
    'wd_cotton.pdf':'wd-cotton-2.pdf',
    'wd_corn2.pdf':'wd-corn2-1.pdf',
    'wd_corn.pdf':'wd-corn-5.pdf',
    'wd_clover.pdf':'wd-clover-1.pdf',
    'wd_citrus.pdf':'wd-citrus-6.pdf',
    'wd_chickpea.pdf':'wd-chickpea-1.pdf',
    'wd_carrot.pdf':'wd-carrot-1.pdf',
    'wd_cabbage.pdf':'wd-cabbage-2.pdf',
    'wd_beet.pdf':'wd-beet-6.pdf',
    'wd_bean.pdf':'wd-bean-2.pdf',
    'wd_barley.pdf':'wd-barley-1.pdf',
    'wd_wheat.pdf':'pest-wheatweeds-9.pdf',
    'pest-misc-final.pdf':'pest-misc-5.pdf',
    'pest-corn-final.pdf':'pest-corn-7.pdf',
    'pest-peach-final.pdf':'pest-peach-8.pdf',
    'pest-apricot-final.pdf':'pest-apricot-1.pdf',
    'pest-banana-final.pdf':'pest-banana-2.pdf',
    'pest-pear-final.pdf':'pest-pear-3.pdf',
    'pest-apple-final.pdf':'pest-apple-11.pdf',
    'pest-cycadpalm-final.pdf':'pest-cycadpalm-1.pdf',
    'pest-datepalm-final.pdf':'pest-datepalm-2.pdf',
    'pest-guava-final.pdf':'pest-guava-5.pdf',
    'pest-olive-final.pdf':'pest-olive-3.pdf',
    'pest-orange-final.pdf':'pest-orange-2.pdf',
    'pest-pomegranate-final.pdf':'pest-pomegranate-3.pdf',
    'pest-tomato-final.pdf':'pest-tomato-23.pdf',
    'pest-potato-final.pdf':'pest-potato-13.pdf',
    'pest-pepper-final.pdf':'pest-pepper-8f.pdf',
    'pest-eggplant-final.pdf':'pest-eggplant-2.pdf',
    'pest-cucumber-final.pdf':'pest-cucumber-8.pdf',
    'pest-zucchini-final.pdf':'pest-zucchini-2.pdf',
    'pest-okra-final.pdf':'pest-okra-6.pdf',
    'pest-cabbage-final.pdf':'pest-cabbage-10.pdf',
    'pest-broccoli-final.pdf':'pest-broccoli-2.pdf',
    'pest-cauliflower-final.pdf':'pest-cauliflower-3.pdf',
    'pest-artichoke-final.pdf':'pest-artichoke-1.pdf',
    'pest-lettuce-final.pdf':'pest-lettuce-1.pdf',
    'pest-spinach-final.pdf':'pest-spinach-1.pdf',
    'pest-strawberry-final.pdf':'pest-strawberry-12.pdf',
    'pest-grape-final.pdf':'pest-grape-33.pdf',
    'pest-citrus-final.pdf':'pest-citrus-22.pdf',
    'pest-mango-full.pdf':'pest-mango-11.pdf',
    'pest-watermelon-final.pdf':'pest-watermelon-8.pdf',
    'pest-wheat-final.pdf':'pest-wheat-8.pdf',
    'pest-faba-final.pdf':'pest-faba-3.pdf',
    'pest-onion-final.pdf':'pest-onion-9.pdf',
    'pest-garlic-final.pdf':'pest-garlic-4.pdf',
    'pest-beet-final.pdf':'pest-beet-15.pdf',
    'pest-cotton-final.pdf':'pest-cotton-12.pdf',
    'pest-hibiscus-final.pdf':'pest-hibiscus-1.pdf',
    'pest-rice-final.pdf':'pest-rice-5.pdf',
    'pest-sugarcane-final.pdf':'pest-sugarcane-4.pdf',
    'pest-peanut-final.pdf':'pest-peanut-7.pdf',
    'pest-sesame-final.pdf':'pest-sesame-2.pdf',
    'pest-sunflower-final.pdf':'pest-sunflower-2.pdf',
    'pest-soybean-final.pdf':'pest-soybean-2.pdf',
    'pest-sweetpotato-final.pdf':'pest-sweetpotato-7.pdf',
    'pest-carrot-final.pdf':'pest-carrot-3.pdf',
    'pest-pumpkin-final.pdf':'pest-pumpkin-2.pdf',
    'pest-kousa-final.pdf':'pest-kousa-1.pdf',
    'pest-seedmelon-final.pdf':'pest-seedmelon-7.pdf',
    'pest-melon-final.pdf':'pest-melon-2.pdf',
    'pest-cantaloupe-final.pdf':'pest-cantaloupe-9.pdf',
    'pest-shahd-final.pdf':'pest-shahd-4.pdf',
    'pest-bean-final.pdf':'pest-bean-6.pdf',
    'pest-lubia-final.pdf':'pest-lubia-4.pdf',
    'pest-pea-final.pdf':'pest-pea-5.pdf'
  };
  function fileOf(f){ return f ? (FILE_MAP[f]||f) : ''; }
  function hasFile(f){ var x=fileOf(f); return !!x && x!=='pest-clover-final.pdf'; }
  function normRow(r){
    var rate = (r.rate && typeof r.rate==='object') ? r.rate : {raw:(r.rate||'').toString()};
    var phi  = (r.phi===''||r.phi===null||r.phi===undefined||r.phi==='-') ? null : r.phi;
    var pg   = (r.pdf_page===''||r.pdf_page===null||r.pdf_page===undefined||r.pdf_page==='-') ? null : r.pdf_page;
    var bp   = (r.book_page===''||r.book_page===null||r.book_page===undefined||r.book_page==='-') ? null : r.book_page;
    return {crop:r.crop||'', pest:r.pest||'', trade:r.trade||'', active:r.active||'',
            rate:rate, phi:phi, book_page:bp, file:fileOf(r.file), pdf_page:pg, __src:r.file||''};
  }

  function load(){
    if(cache.ready) return Promise.resolve(cache);
    if(cache.loading) return cache.loading;
    cache.loading = Promise.all([
      fetch('data/library.json?v=492').then(function(r){return r.json()}).catch(function(){return []}),
      fetch('data/rates.json').then(function(r){return r.json()}).catch(function(){return []}),
      fetch('data/actives-ar.json?v=492').then(function(r){return r.json()}).catch(function(){return {}}),
      fetch('data/nutrients.json?v=492').then(function(r){return r.json()}).catch(function(){return []}),
      fetch('data/disease-images.json?v=622').then(function(r){return r.json()}).catch(function(){return []}),
      fetch('data/growth.json?v=492').then(function(r){return r.json()}).catch(function(){return {sections:[]}}),
      fetch('data/crops.json?v=492').then(function(r){return r.json()}).catch(function(){return []}),
      fetch('data/nutrient-images.json?v=492').then(function(r){return r.json()}).catch(function(){return {items:[]}}),
      fetch('data/extra-pests.json?v=622').then(function(r){return r.json()}).catch(function(){return []}),
      fetch('data/book2026.json?v=492').then(function(r){return r.json()}).catch(function(){return {products:[]}})
    ]).then(function(a){
      var lib=(a[0]||[]).map(normRow), oldR=(a[1]||[]);
      cache.rates = lib.length ? lib : oldR;
      cache.ar=a[2]||{}; cache.nuts=a[3]||[]; cache.dimgs=a[4]||[];
      cache.growth=(a[5]&&a[5].sections)||[]; cache.crops=a[6]||[];
      cache.nimgs={}; ((a[7]&&a[7].items)||[]).forEach(function(x){ if(x&&x.name&&x.img) cache.nimgs[norm(x.name)]=x; });
      cache.extra=(a[8]||[]);
      /* طبقة بيانات الموقع: كل سطر (محصول × آفة) بيتحوّل لصف بحث زي صفوف المكتبة */
      cache.b26=[];
      var known={}, knownSq={};
      (cache.rates||[]).forEach(function(r){ if(r.pest){ known[norm(r.pest)]=r.pest; knownSq[squash(r.pest)]=r.pest; } });
      function cleanPest(s){
        var t=String(s||'').replace(/\s+/g,' ').trim();
        t=t.replace(/^[\)\s]+/,'').replace(/\s*الآفة$/,'').replace(/^النيماتودانيماتودا/,'نيماتودا');
        /* أقواس مش متوازنة من استخراج الـPDF: نقصّ عند أول قوس */
        if((t.match(/\(/g)||[]).length !== (t.match(/\)/g)||[]).length){
          var i=Math.min.apply(null,[t.indexOf('('),t.indexOf(')')].filter(function(x){return x>-1}));
          if(i>2) t=t.slice(0,i).trim();
        }
        /* كلمة اتقسمت في الاستخراج: «الج رب» -> «الجرب» */
        var w=t.split(' ');
        if(w.length===2 && w[1].length<=2) t=w[0]+w[1];
        if(t.length>40 || t.length<3 || /\s\./.test(t)) return '';
        /* أسماء مشوّشة من استخراج الـPDF: حروف مكسورة أو أقواس مقلوبة أو زيادة «الآفة» */
        if(/آ[^\s]|[^\s]آ/.test(t) || t.indexOf('الآفة')>-1 || /\)\s*\S+\(/.test(t)) return '';
        if(/^\(/.test(t) || /الإصابة|مظهر|الأعراض/.test(t)) return '';
        t=t.replace(/\s+(الحشرات|الأكاروسات|الاكاروسات|الأمراض|الامراض)$/,'').trim();
        if(/\sفى$/.test(t)) return '';
        if(t.split(' ').some(function(w){ return w.length<2; })) return '';
        if(knownSq[squash(t)]) return knownSq[squash(t)];
        var base=t.replace(/\s*\([^)]*\)?\s*$/,'').trim();
        if(base && base!==t && known[norm(base)]) return known[norm(base)];
        return t;
      }
      ((a[9]&&a[9].products)||[]).forEach(function(p){
        (p.crops||[]).forEach(function(c){
          var pn=cleanPest(c.pest);
          if(!pn) return;
          cache.b26.push({crop:c.crop||'', pest:pn, trade:p.trade||'', active:p.active||'',
            rate:{raw:(c.rate||'')}, phi:(c.phi===undefined||c.phi===null||c.phi==='')?null:c.phi,
            book_page:(c.page||null), file:'', pdf_page:null,
            pest_type:c.pest_type||'', yr:2026, __ar:p.active_ar||'', __hay:[]});
        });
      });
      cache.b26.forEach(function(r){
        var ar=r.__ar?[norm(r.__ar),squash(r.__ar)]:[];
        r.__hay=[norm(r.active),squash(r.active),norm(r.trade),squash(r.trade)].concat(ar);
        r.__weak=[norm(r.crop),norm(r.pest),squash(r.crop),squash(r.pest)];
      });
      cache.ready=true;
      cache.nuts.forEach(function(n){
        n.__hay=[norm(n.name),squash(n.name),norm(n.symbol),squash(n.symbol)]
          .concat((n.symptoms||[]).map(norm)).concat((n.crops||[]).map(norm));
      });
      cache.rates.forEach(function(r){
        var ar=arOf(r.active);
        r.__hay=[norm(r.active),squash(r.active),norm(r.trade),squash(r.trade)]
          .concat(ar.all.map(norm)).concat(ar.all.map(squash));
        r.__ar=ar.label;
        r.__weak=[norm(r.crop),norm(r.pest),squash(r.crop),squash(r.pest)];
      });
      return cache;
    });
    return cache.loading;
  }

  /* كل كلمات البحث موجودة في نفس الاسم بأي ترتيب */
  function tokensScore(r, toks){
    if(!toks.length) return 99;
    var all=(r.__hay||[]).join(' ')+' '+(r.__weak||[]).join(' ');
    var words=all.split(/\s+/).map(stripAl).filter(Boolean);
    for(var i=0;i<toks.length;i++){
      var tk=toks[i];
      if(all.indexOf(tk)>-1) continue;
      var hit=false;
      for(var j=0;j<words.length;j++){
        var w=words[j];
        if(Math.abs(w.length-tk.length)>1) continue;
        if(lev(tk,w,1)<=1){ hit=true; break; }
      }
      if(!hit) return 99;
    }
    return 4;
  }

  function scoreRow(r,t,ts){
    var best=99,i,h,hs;
    if(r.__weak){
      for(i=0;i<r.__weak.length;i++){
        h=r.__weak[i];
        if(h&&h.indexOf(t)>-1){ best=3; break; }
      }
    }
    for(i=0;i<r.__hay.length;i++){
      h=r.__hay[i]; hs=squash(h);
      if(h===t||hs===ts) return 0;
      if(h.indexOf(t)===0||(ts.length>1&&hs.indexOf(ts)===0)){ if(best>1) best=1; }
      else if(h.indexOf(t)>-1||(ts.length>1&&hs.indexOf(ts)>-1)){ if(best>2) best=2; }
    }
    return best;
  }

  /* rows matching a term, best first, deduplicated by trade+rate */
  function rows(term, limit){
    var t=norm(term), ts=squash(term), out=[], seen={};
    if(t.length<2) return out;
    var toks=tokensOf(t);
    var vs=allVariants(term).map(function(v){ return {v:v, s:squash(v)} });
    (cache.rates||[]).forEach(function(r){
      var s=99;
      vs.forEach(function(x){ var sc=scoreRow(r,x.v,x.s); if(sc<s) s=sc; });
      if(s===99 && toks.length>1) s=tokensScore(r, toks);
      if(s<99){
        var k=r.trade+'|'+(r.rate&&r.rate.raw||'')+'|'+r.crop;
        if(!seen[k]){ seen[k]=1; out.push({s:s, r:r}); }
      }
    });
    (cache.b26||[]).forEach(function(r){
      var s=99;
      vs.forEach(function(x){ var sc=scoreRow(r,x.v,x.s); if(sc<s) s=sc; });
      if(s===99 && toks.length>1) s=tokensScore(r, toks);
      if(s<99){
        var k=r.trade+'|'+(r.rate&&r.rate.raw||'')+'|'+r.crop;
        if(!seen[k]){ seen[k]=1; out.push({s:s, r:r}); }
      }
    });
    out.sort(function(a,b){ return a.s-b.s || (a.r.active<b.r.active?-1:1); });
    return out.slice(0, limit||40).map(function(x){ return x.r; });
  }

  function pdfHref(r){
    if(!r || !r.file) return '';
    return 'pdf/'+encodeURIComponent(r.file)+(r.pdf_page? '#page='+r.pdf_page : '');
  }

  /* product-level markup: trade name, active, use, rate, PHI, source file */
  function renderRows(list, opts){
    opts=opts||{};
    if(!list.length) return '';
    var html='<div class="prod-grid">';
    list.forEach(function(r){
      html+='<div class="prod">'
        + '<div class="prod-top"><a href="products.html?t='+encodeURIComponent(r.trade)+'" style="color:inherit"><b>'+esc(r.trade)+'</b></a>'
        +   '<span class="prod-use">'+esc(r.crop)+' — '+esc(r.pest)+'</span></div>'
        + '<div class="prod-active">'+esc(r.active)+(r.__ar?' — '+esc(r.__ar):'')+'</div>'
        + '<div class="prod-nums"><span>'+esc(r.rate.raw||'—')+'</span><span>أمان '+(r.phi?r.phi+' يوم':'—')+'</span><span>ص '+esc(r.book_page||'—')+'</span></div>'
        + (pdfHref(r)
            ? '<a class="prod-src" href="'+pdfHref(r)+'" target="_blank" rel="noopener">من بيانات الموقع اجرو تيك جروب'+(r.pdf_page?' — صفحة '+esc(r.pdf_page):'')+'</a>'
            : '<span class="prod-src">الملف قيد الإضافة — البيانات'+(r.book_page?' صفحة '+esc(r.book_page):'')+'</span>')
        + '</div>';
    });
    html+='</div>';
    return html;
  }

  /* nutrient-deficiency matches: name, symbol, symptom text, crops */
  var NUT_STOP={'نقص':1,'عنصر':1,'عناصر':1,'اعراض':1,'أعراض':1,'في':1,'من':1,'علي':1,'على':1,'ال':1,'و':1};
  function stripAl(w){ return w.replace(/^ال/,''); }
  function nutrients(term, limit){
    if(!cache.ready) return [];
    var t=norm(term), ts=squash(term);
    if(t.length<2) return [];
    var toks=t.split(/\s+/).map(stripAl).filter(function(w){ return w.length>=2 && !NUT_STOP[w] });
    var scored=[];
    (cache.nuts||[]).forEach(function(n){
      var name=stripAl(norm(n.name)), sym=norm(n.symbol), best=99;
      if(name===t||stripAl(t)===name||sym===t) best=0;
      else if(toks.some(function(w){ return w===name || sym===w })) best=1;
      else if(name.indexOf(stripAl(t))===0||toks.some(function(w){ return name.indexOf(w)===0 })) best=2;
      else if(name.indexOf(stripAl(t))>-1||toks.some(function(w){ return name.indexOf(w)>-1 })) best=3;
      else {
        var hay=n.__hay||[];
        if(toks.some(function(w){ return hay.some(function(h){ return h.indexOf(w)>-1 }) })) best=4;
        else if(stripAl(t).length>2 && hay.some(function(h){ return h.indexOf(stripAl(t))>-1 })) best=4;
      }
      if(best<99) scored.push({n:n,s:best});
    });
    scored.sort(function(a,b){ return a.s-b.s || a.n.order-b.n.order });
    return scored.slice(0, limit||6).map(function(x){ return x.n });
  }

  function renderNutrients(list){
    if(!list||!list.length) return '';
    var html='<div class="prod-grid nut-grid">';
    list.forEach(function(n){
      var ni=(cache.nimgs||{})[norm(n.name)]||null;
      var src=(n.images&&n.images[0]&&n.images[0].src)||(ni&&ni.img)||'';
      var alt=(n.images&&n.images[0]&&n.images[0].alt)||('أعراض نقص '+n.name);
      var img=src?'<img class="prod-img" src="'+esc(src)+'" alt="'+esc(alt)+'" loading="lazy">':'';
      var cred=ni&&(ni.credit||ni.crop)
        ? '<span class="prod-src" style="font-size:10.5px;color:#8a978c">'
          + (ni.crop?'المحصول: '+esc(ni.crop)+' · ':'') + esc((ni.credit||'')+(ni.license?' — '+ni.license:'')) + '</span>'
        : '';
      html+='<a class="prod prod-nut" href="nutrients.html#n-'+esc(n.key)+'">'
        + img
        + '<div class="prod-top"><b>نقص '+esc(n.name)+'</b><span class="prod-use">'+esc(n.symbol)+'</span></div>'
        + '<div class="prod-active">'+esc((n.symptoms||[]).slice(0,2).join(' · '))+'</div>'
        + '<div class="prod-nums"><span>'+esc((n.crops||[]).slice(0,3).join(' · '))+'</span></div>'
        + cred
        + '<span class="prod-src">الأعراض والمحاصيل والعلاج ←</span>'
        + '</a>';
    });
    html+='</div>';
    return html;
  }

  /* فهرس الأمراض والآفات: من جداول المبيدات + صور الأمراض */
  function diseaseIndex(){
    if(cache.__didx) return cache.__didx;
    var m={};
    (cache.rates||[]).concat(cache.b26||[]).forEach(function(r){
      if(!r.pest) return;
      var k=norm(r.pest);
      if(!m[k]) m[k]={name:r.pest,crops:{},n:0,file:'',page:null,img:null,actives:[],trades:[]};
      m[k].n++;
      m[k].crops[r.crop]=(m[k].crops[r.crop]||0)+1;
      if(r.active && m[k].actives.indexOf(r.active)<0) m[k].actives.push(r.active);
      if(r.trade && m[k].trades.indexOf(r.trade)<0 && m[k].trades.length<4) m[k].trades.push(r.trade);
      if(!m[k].file && r.file){ m[k].file=r.file; m[k].page=r.pdf_page; }
    });
    var byName={}, byBase={};
    function base(s){
      var x=(s||'').toString().replace(/\([^)]*\)/g,' ').replace(/\s+/g,' ').trim();
      x=x.replace(/^ال/,'');
      return norm(x);
    }
    (cache.dimgs||[]).forEach(function(d){
      if(!d.disease) return;
      var k=norm(d.disease);
      if(!byName[k] || (d.rank||0)>(byName[k].rank||0)) byName[k]=d;
      var bk=base(d.disease);
      if(bk && (!byBase[bk] || (d.rank||0)>(byBase[bk].rank||0))) byBase[bk]=d;
      (d.aliases||[]).forEach(function(a){ var ak=norm(a); if(!byName[ak]) byName[ak]=d; var ab=base(a); if(ab && !byBase[ab]) byBase[ab]=d; });
    });
    Object.keys(m).forEach(function(k){
      var hit=byName[k] || byBase[base(m[k].name)];
      if(hit){ m[k].img=hit.img; m[k].imgFile=hit.file; m[k].imgPage=hit.page; }
      m[k].cropList=Object.keys(m[k].crops).sort(function(a,b){ return m[k].crops[b]-m[k].crops[a] });
      m[k].__k=k;
    });
    cache.__didx=Object.keys(m).map(function(k){return m[k]});
    return cache.__didx;
  }

  function diseases(term, limit){
    if(!cache.ready) return [];
    var t=norm(term);
    if(t.length<2) return [];
    var vs=allVariants(term), toks=t.split(/\s+/).map(stripAl).filter(function(w){return w.length>=2 && !NUT_STOP[w]});
    var out=[], seen={};
    diseaseIndex().forEach(function(d){
      var name=norm(d.name), sn=squash(d.name), best=99;
      vs.forEach(function(v){
        var sv=squash(v), b=99;
        if(name===v||sn===sv) b=0;
        else if(name.indexOf(v)===0||sn.indexOf(sv)===0) b=1;
        else if(name.indexOf(v)>-1||sn.indexOf(sv)>-1) b=2;
        if(b<best) best=b;
      });
      if(best===99 && toks.some(function(w){return name.indexOf(w)>-1})) best=3;
      if(best<99 && !seen[name]){ seen[name]=1; out.push({d:d,s:best}); }
    });
    out.sort(function(a,b){ return a.s-b.s || b.d.n-a.d.n });
    return out.slice(0, limit||6).map(function(x){ return x.d });
  }

  /* ===== فهرس موحّد لكل المحاصيل: اسم الآفة/المرض -> المحاصيل والأقسام والصفحات والصورة والمبيدات ===== */
  function pestIndex(){
    if(cache.__pidx) return cache.__pidx;
    var map={}, MERGE={}, DROP={};
    [['حشيشة السعد','السعد (حشيشة السعد)'],['السعد','السعد (حشيشة السعد)'],
     ['نيماتودا التدهور البطئ (في الأشجار المثمرة)','نيماتودا التدهور البطئ'],
     ['نيماتودا التدهور البطئ (في الغرس الحديث)','نيماتودا التدهور البطئ']
    ].forEach(function(pr){ MERGE[norm(pr[0])]=pr[1]; });
    DROP[norm('تجفيف المجموع الخضرى للنبات')]=1;
    (cache.rates||[]).concat(cache.b26||[]).forEach(function(r){
      if(!r.pest) return;
      var k=norm(r.pest), label=MERGE[k];
      if(DROP[k]) return;
      if(label) k=norm(label);
      var e=map[k];
      if(!e){ e=map[k]={key:k,name:label||r.pest,n:0,crops:{},trades:[],actives:[],files:{},names:{}}; }
      e.n++; e.names[label||r.pest]=(e.names[label||r.pest]||0)+1;
      e.__tr=e.__tr||{}; if(r.trade) e.__tr[norm(r.trade)]=1; if(r.yr) e.__y26=(e.__y26||0)+1;
      if(r.crop){
        var c=e.crops[r.crop]||(e.crops[r.crop]={name:r.crop,n:0,pages:[],trades:[],actives:[]});
        c.n++;
        if(r.trade&&c.trades.indexOf(r.trade)<0) c.trades.push(r.trade);
        if(r.active&&c.actives.indexOf(r.active)<0) c.actives.push(r.active);
        if(r.file){
          var pg=r.pdf_page||null;
          if(!c.pages.some(function(x){ return x.file===r.file && String(x.page)===String(pg); }))
            c.pages.push({file:r.file,page:pg,book:r.book_page||null});
          if(!e.files[r.file]) e.files[r.file]={file:r.file,pages:[]};
          if(pg&&e.files[r.file].pages.indexOf(pg)<0) e.files[r.file].pages.push(pg);
        }
      }
      if(r.trade&&e.trades.length<10&&e.trades.indexOf(r.trade)<0) e.trades.push(r.trade);
      if(r.active&&e.actives.indexOf(r.active)<0) e.actives.push(r.active);
    });
    var out=Object.keys(map).map(function(k){
      var e=map[k], best=null, bc=-1;
      if(isGenericPest(e.name)||/^[أ-ي]\s*—/.test(e.name)||/^(معاملة بذرة)/.test(e.name)) return null;
      Object.keys(e.names).forEach(function(nm){ if(e.names[nm]>bc){ bc=e.names[nm]; best=nm; } });
      e.name=best||e.name;
      e.cropList=Object.keys(e.crops).map(function(c){ return e.crops[c]; }).sort(function(a,b){ return b.n-a.n; });
      if(e.__tr && Object.keys(e.__tr).length) e.n=Object.keys(e.__tr).length;
      e.cropCount=e.cropList.length;
      e.fileList=Object.keys(e.files).map(function(f){ return e.files[f]; });
      e.img=imgFor(e.name)||'';
      delete e.names; delete e.__tr;
      return e;
    });
    out=out.filter(Boolean);
    var seenKey={};
    out.forEach(function(e){ seenKey[e.key]=1; });
    (cache.extra||[]).forEach(function(x){
      if(!x||!x.name) return;
      var k=norm(x.name);
      if(seenKey[k]) return;
      seenKey[k]=1;
      var crops={};
      (x.crops||[]).forEach(function(c){ crops[c]={name:c,n:1,pages:[],trades:[],actives:[]}; });
      out.push({key:k, name:x.name, n:(x.products||[]).length, crops:crops,
                cropList:Object.keys(crops).map(function(c){ return crops[c]; }),
                cropCount:Object.keys(crops).length,
                trades:(x.products||[]).map(function(pr){ return pr.trade; }).filter(Boolean).slice(0,10),
                actives:(x.actives||[]).slice(0,6),
                files:{}, fileList:[], img:x.image||'', extra:true, ref:x});
    });
    out.sort(function(a,b){ return b.cropCount-a.cropCount || b.n-a.n; });
    cache.__pidx=out; cache.__pidxBy={};
    out.forEach(function(e){ cache.__pidxBy[e.key]=e; });
    return out;
  }
  function pestFind(name){
    pestIndex();
    var k=norm(name), kk=k.replace(/^ال/,''), lk=looseKey(name), hit=null;
    if(cache.__pidxBy[k]) return cache.__pidxBy[k];
    if(cache.__pidxBy[kk]) return cache.__pidxBy[kk];
    var vs=variants(name);
    vs.forEach(function(v){ if(!hit&&cache.__pidxBy[v]) hit=cache.__pidxBy[v]; });
    if(hit) return hit;
    var exHit=null;
    (cache.extra||[]).forEach(function(x){
      if(exHit||!x||!x.name) return;
      var names=[x.name].concat(x.aliases||[]);
      if(names.some(function(n){ var nn=norm(n); return nn && (nn===k||nn===kk||vs.indexOf(nn)>-1); })) exHit=x;
    });
    if(exHit && cache.__pidxBy[norm(exHit.name)]) return cache.__pidxBy[norm(exHit.name)];
    var core=k.replace(/\([^)]*\)/g,' ').replace(/\s+/g,' ').trim();
    var best=null, bestScore=0;
    pestIndex().forEach(function(e){
      var ek=e.key.replace(/^ال/,''), score=0;
      if(looseKey(e.name)===lk) score=100;
      else if(core.length>=4 && (ek.indexOf(core)>-1||core.indexOf(ek)>-1)) score=50+Math.min(core.length,ek.length);
      else if(k.length>=3 && (ek.indexOf(k)>-1||k.indexOf(ek)>-1)) score=20+Math.min(k.length,ek.length);
      if(score>bestScore){ bestScore=score; best=e; }
    });
    return best;
  }



  function isGenericPest(name){
    var n=norm(name);
    return n.indexOf('—')>-1 || n.indexOf(' - ')>-1 || /^(حشرات|امراض|حشائش)$/.test(n) || n.indexOf('معامله بذره')>-1;
  }
  function renderDiseases(list){
    if(!list||!list.length) return '';
    var html='<div class="prod-grid">';
    list.filter(function(d){ return !isGenericPest(d.name); }).forEach(function(d){
      var e=pestFind(d.name);
      var nm=(e&&e.name)||d.name;
      var img=(e&&e.img)||d.img||'';
      var cl=(e&&e.cropList)||[], cc=(e&&e.cropCount)||cl.length;
      var crops=cl.slice(0,3).map(function(c){ return c.name; }).join(' · ');
      var more=cc>3? ' +'+(cc-3)+' محصول تاني':'';
      var trades=((e&&e.trades)||d.trades||[]).slice(0,3).join('، ');
      var acts=((e&&e.actives)||d.actives||[]).slice(0,2).join('، ');
      var _href=((e&&e.ref&&e.ref.href)||('diseases.html?q='+encodeURIComponent(nm)));
      html+='<div class="prod prod-nut">'
        + (img?'<img class="prod-img" src="'+esc(img)+'" alt="'+esc(nm)+'" loading="lazy">':'')
        + '<div class="prod-top"><a href="'+esc(_href)+'" style="color:inherit"><b>'+esc(nm)+'</b></a><span class="prod-use">'+((e&&e.extra&&!e.n)?'بدون مبيد معتمد':(((e&&e.n)||d.n)+' مبيد'))+'</span></div>'
        + '<div class="prod-active" style="color:#2f6b3f;font-weight:700">موجودة في '+cc+' محصول</div>'
        + '<div class="prod-active">'+esc(crops+more)+'</div>'
        + (trades?'<div class="prod-nums"><span>'+esc(trades)+'</span></div>':'')
        + (acts?'<div class="prod-active" style="color:#6b7a6b">'+esc(acts)+'</div>':'')
        + '<span class="prod-src"><a href="'+esc(_href)+'">افتح الصفحة ←</a></span>'
        + '<span class="prod-src"><a href="products.html?t='+encodeURIComponent(nm)+'">المستحضرات المسجّلة على '+esc(nm)+' بالمعدلات ←</a></span>'
        + '</div>';
    });
    html+='</div>';
    return html;
  }


  function pestsList(){
    var m={}, out=[];
    (cache.rates||[]).forEach(function(r){ if(r.pest) m[r.pest]=(m[r.pest]||0)+1; });
    Object.keys(m).forEach(function(k){ out.push({name:k,n:m[k]}); });
    return out;
  }


  /* ===== مجموعات البحث: الكلمة العامة تطلّع كل أفرادها ===== */
  var GROUPS=[
    {id:'afan', keys:['اعفان','عفن'], title:'أعفان', pats:['عفن','اعفان']},
    {id:'lafahat', keys:['لفحات','لفحه'], title:'لفحات', pats:['لفحه','لفحة']},
    {id:'sada', keys:['صدأ'], title:'صدأ', pats:['صدأ'], excl:['حلم','اكاروس']},
    {id:'bayad', keys:['بياض'], title:'بياض', pats:['بياض']},
    {id:'zabol', keys:['ذبول','امراض الجذور'], title:'ذبول وأمراض الجذور والتاج', pats:['ذبول','الجذور','موت البادرات','القمه','مرض الجذر']},
    {id:'nema', keys:['نيماتودا'], title:'نيماتودا', pats:['نيماتودا']},
    {id:'hashaesh', keys:['حشائش'], title:'حشائش', pats:['حشائش'], cards:['cabbage-10','beans-16']},
    {id:'amrad', keys:['امراض'], title:'أمراض', groups:['fungal','bact','viral']},
    {id:'fungal', keys:['فطري','امراض فطريه'], title:'أمراض فطرية',
     pats:['بياض','صدأ','عفن','اعفان','لفحه','لفحة','انثراكنوز','جرب','تبقع','ذبول','قشور','تفحم','لطعه','ندوه','قرنفلى','تصمغ','ابيضاض','تجعد'],
     excl:['بكتيري','فيروس','نيماتودا','حلم','اكاروس']},
    {id:'bact', keys:['بكتيري','امراض بكتيريه'], title:'أمراض بكتيرية', pats:['بكتيري']},
    {id:'viral', keys:['فيروسي','فيروس','امراض فيروسيه'], title:'أمراض فيروسية', pats:['فيروس']},
    {id:'insects', keys:['حشرات','حشره'], title:'حشرات',
     pats:['حشره','حشرات','دوده','ديدان','ذبابه','ذباب','تربس','بق','دقيق','سوسه','حفار','صانعات','خنفساء','فراشه','ثاقبات','توتا','من']},
    {id:'mites', keys:['اكاروس','حلم','عنكبوت','ميتس'], title:'أكاروس (ميتس)', pats:['اكاروس','حلم','عنكبوت']},
    {id:'nutr', keys:['نقص عناصر','نقص'], title:'نقص عناصر', nutrients:true}
  ];
  function tokens(s){ return norm(s).split(' ').filter(Boolean); }
  function nameHit(name, pats, excl){
    var t=tokens(name), flat=norm(name);
    if(excl){ for(var i=0;i<excl.length;i++){ if(flat.indexOf(norm(excl[i]))>-1) return false; } }
    for(var j=0;j<pats.length;j++){
      var p=norm(pats[j]);
      if(p.length<=3){ if(t.indexOf(p)>-1) return true; }
      else if(flat.indexOf(p)>-1) return true;
    }
    return false;
  }
  function groupFor(term){
    var t=norm(term);
    if(!t||t.length<2) return null;
    var i,j,g,k;
    for(i=0;i<GROUPS.length;i++){ g=GROUPS[i];
      for(j=0;j<g.keys.length;j++){ if(t===norm(g.keys[j])) return g; }
    }
    for(i=0;i<GROUPS.length;i++){ g=GROUPS[i];
      for(j=0;j<g.keys.length;j++){ k=norm(g.keys[j]);
        if(k.length>=4 && (t.indexOf(k)===0||k.indexOf(t)===0)) return g; }
    }
    return null;
  }

  function looseKey(s){
    var x=norm(s).replace(/\([^)]*\)/g,' ').replace(/[^\u0621-\u064Aa-z0-9\s]/g,' ').replace(/\s+/g,' ').trim();
    return x.split(' ').filter(Boolean).sort().join(' ');
  }
  function imgFor(name){
    var n=norm(name), lk=looseKey(name), hit=null, loose=null;
    (cache.dimgs||[]).forEach(function(im){
      var names=[im.disease].concat(im.aliases||[]);
      names.forEach(function(x){
        var nx=norm(x); if(!nx) return;
        if(!hit && nx===n) hit=im;
        if(!loose && looseKey(x)===lk) loose=im;
      });
    });
    if(!hit) hit=loose;
    if(!hit){
      (cache.dimgs||[]).forEach(function(im){
        if(hit) return;
        var names=[im.disease].concat(im.aliases||[]);
        if(names.some(function(x){ var nx=norm(x); return nx && nx.length>=5 && (nx.indexOf(n)>-1||n.indexOf(nx)>-1); })) hit=im;
      });
    }
    return hit && hit.img ? hit.img : '';
  }

  function pestItems(g){
    var items=[];
    pestIndex().forEach(function(e){
      if(!nameHit(e.name, g.pats||[], g.excl)) return;
      items.push({name:e.name, n:e.n, trades:e.trades.slice(0,3),
                  crops:e.cropList.slice(0,3).map(function(c){ return c.name; }),
                  cropCount:e.cropCount, img:e.img, kind:'disease'});
    });
    items.sort(function(a,b){ return b.n-a.n; });
    return items;
  }

  function nutrItems(g){
    return (cache.nuts||[]).map(function(n){
      var rs=(cache.rates||[]).filter(function(r){ return norm(r.pest).indexOf(norm(n.name))>-1; });
      var ni=(cache.nimgs||{})[norm(n.name)]||null;
      return {name:n.name, n:rs.length, trades:[], crops:(n.crops||[]).slice(0,3),
              img:ni?ni.img:'', credit:ni?ni.credit:'', license:ni?ni.license:'', cropOne:ni?ni.crop:'',
              kind:'nutrient', key:n.key};
    });
  }
  function cardHtml(it){
    var href = it.kind==='nutrient' ? 'nutrients.html?n='+encodeURIComponent(it.key||'') : 'diseases.html?d='+encodeURIComponent(it.name);
    var img = it.img
      ? '<img src="'+esc(it.img)+'" alt="'+esc(it.name)+'" loading="lazy" style="width:100%;height:110px;object-fit:cover;border-radius:10px;display:block">'
      : '';
    var trades = it.trades.length ? it.trades.join(' · ') : '';
    return '<a class="grp-card" href="'+href+'" style="display:block;text-decoration:none;color:inherit;border:1px solid #e2e8e2;border-radius:14px;padding:8px;background:#fff">'
      + img
      + '<b style="display:block;margin:8px 0 4px;font-size:14px">'+esc(it.name)+'</b>'
      + '<span style="display:block;font-size:12px;color:#4b7a4b;margin-bottom:4px">'+it.n+' مبيد'+(it.cropCount?' · '+it.cropCount+' محصول':(it.crops.length?' · '+esc(it.crops.join('، ')):''))+'</span>'
      + (it.kind==='nutrient' && (it.cropOne||it.credit)
          ? '<span style="display:block;font-size:10.5px;color:#8a978c;line-height:1.5;margin-bottom:4px">'
            + (it.cropOne?'المحصول: '+esc(it.cropOne)+' · ':'')
            + esc((it.credit||'') + (it.license?' — '+it.license:'')) + '</span>'
          : '')
      + '<span style="display:block;font-size:12px;color:#6b7a6b">'+esc(trades)+'</span></a>';
  }
  function groupCards(g){
    if(!g) return {title:'', count:0, html:''};
    if(g.groups){
      var parts=[], total=0;
      g.groups.forEach(function(id){
        var sub=null; GROUPS.forEach(function(x){ if(x.id===id) sub=x; });
        if(!sub) return;
        var items=pestItems(sub); total+=items.length;
        if(!items.length) return;
        parts.push('<div class="rate-head" style="margin-top:14px"><h3>'+esc(sub.title)+'</h3><span>'+items.length+' نتيجة</span></div>'
          +'<div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:10px">'+items.map(cardHtml).join('')+'</div>');
      });
      return {title:g.title, count:total, html:parts.join('')};
    }
    var items = g.nutrients ? nutrItems(g) : pestItems(g);
    var html='<div class="rate-head"><h3>'+esc(g.title)+'</h3><span>'+items.length+' نتيجة</span></div>'
      +'<div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:10px">'+items.map(cardHtml).join('')+'</div>';
    if(g.cards && g.cards.length){
      html+='<div class="h-group" style="margin-top:12px"><h4>ملفات فيها قسم حشائش</h4><div class="h-list">'
        + g.cards.map(function(cid){
            return '<a class="h-item" href="library.html#'+cid+'"><b>'+esc(cid==='cabbage-10'?'الكرنب والحشائش':'الفاصوليا والحشائش')+'</b><span>ملف PDF من المكتبة</span></a>';
          }).join('')+'</div></div>';
    }
    return {title:g.title, count:items.length, html:html};
  }


  /* ---------- منظمات النمو / التحجيم / التزهير (بيانات الشركات مع البيانات) ---------- */
  var GROWTH_KW={
    pgr:['منظمات النمو','منظم نمو','هرمونات النبات'],
    sizing:['التحجيم','تكبير الثمار','تكبير الحجم','تقصير الساق','الرقاد'],
    flowering:['التزهير','تحفيز التزهير','تثبيت العقد','عقد الثمار']
  };
  function gnorm(s){ return norm(s).replace(/\u064A/g,''); }
  function growthHref(r){ return (r.page||'pgr.html')+(r.anchor?'#'+r.anchor:'') }
  function growth(term, limit){
    if(!cache.ready) return [];
    var t=gnorm(term); if(t.length<2) return [];
    var toks=t.split(' ').map(function(w){ return w.replace(/^ال/,'') }).filter(function(w){ return w.length>=2 });
    var out=[];
    (cache.growth||[]).forEach(function(sec){
      var kw=(GROWTH_KW[sec.key]||[]).map(gnorm);
      var secHit = kw.some(function(k){ return k===t || (t.length>=4 && k.indexOf(t)>-1) });
      (sec.rows||[]).forEach(function(r){
        var hay=gnorm([r.crop,r.active_ar,r.active_en,r.trade_name,r.use].join(' '));
        if(secHit || (toks.length && toks.every(function(w){ return hay.indexOf(w)>-1 }))) out.push(r);
      });
    });
    return out.slice(0, limit||18);
  }
  function renderGrowth(list){
    if(!list||!list.length) return '';
    var html='<div class="prod-grid">';
    list.forEach(function(r){
      var href=esc(growthHref(r));
      html+='<div class="prod acc" role="button" tabindex="0" aria-expanded="false">'
        + '<div class="acc-head"><div class="prod-top"><b>'+esc(r.trade_name)+'</b><span class="prod-use">'+esc(r.crop)+'</span></div>'
        + '<span class="acc-caret" aria-hidden="true">+</span></div>'
        + '<div class="acc-brief">'+esc(r.active_ar)+'</div>'
        + '<div class="acc-panel" hidden>'
        + '<div class="prod-active">'+esc(r.active_ar)+(r.active_en?' — '+esc(r.active_en):'')+'</div>'
        + '<div class="prod-nums"><span>'+esc(r.rate)+'</span>'+(r.rate_verified?'':'<span>غير متحققة</span>')+'</div>'
        + (r.use?'<div class="acc-use">'+esc(r.use)+'</div>':'')
        + '<a class="acc-open" href="'+href+'">افتح الصفحة ←</a>'
        + '</div></div>';
    });
    return html+'</div>';
  }


  /* ---------- أسماء بديلة: عربي/إنجليزي/علمي ---------- */
  var SYN=[
    ['الذبابة البيضاء','ذبابة بيضاء','whitefly','white flies','bemisia','بيميسيا'],
    ['التربس','تربس','thrips','thrip','thysanoptera'],
    ['البق الدقيقي','بق دقيقي','mealybug','mealy bug','planococcus','pseudococcus'],
    ['الحشرات القشرية','قشرية','الحشرة القشرية','scale','scales','coccoidea','soft scale'],
    ['الاكاروس','اكاروس','العنكبوت الاحمر','عنكبوت احمر','mites','mite','tetranychus','spider mite'],
    ['نيماتودا','نيماتود','nematode','nematodes','meloidogyne','root knot'],
    ['دودة الحشد','الحشد','دودة الحشد الخريفية','fall armyworm','spodoptera'],
    ['المن','من','aphid','aphids','aphidoidea'],
    ['صانعة الانفاق','توتا','tuta','leafminer','tuta absoluta','توتا ابسليوتا','توتا أبسليوتا'],
    ['الصدا','صدا','rust','puccinia'],
    ['البياض الدقيقي','powdery mildew','erysiphe'],
    ['البياض الزغبي','downy mildew','plasmopara'],
    ['اللفحة','لفحة','blight','alternaria','phytophthora'],
    ['الذبول','ذبول','wilt','fusarium'],
    ['الحلزون','القواقع','قواقع','snail','snails'],
    ['الفئران','فئران','rats','rodents'],
    /* أسماء المحاصيل الدارجة والأخطاء الشائعة في كتابتها */
    ['الطماطم','طماطم','بندوره','بندورة','طماطه','tomato'],
    ['الباذنجان','باذنجان','بتنجان','بادنجان','eggplant','aubergine'],
    ['الكوسة','كوسه','كوسا','zucchini','courgette'],
    ['الخيار','خيار','خياره','cucumber'],
    ['الفلفل','فلفل','فلفل رومي','شطه','شطة','pepper','capsicum'],
    ['البسلة','بسله','بازلاء','pea'],
    ['الفاصوليا','فاصوليا','فصوليا','فاصوليه','bean'],
    ['اللوبيا','لوبيا','لوبيه','cowpea'],
    ['البامية','باميه','okra'],
    ['الفراولة','فراوله','strawberry'],
    ['المانجو','مانجو','مانجا','مانجه','mango'],
    ['الجوافة','جوافه','جوافة','guava'],
    ['البطيخ والشمام','بطيخ','شمام','watermelon','melon'],
    ['الكنتالوب','كنتالوب','cantaloupe'],
    ['الأرز','ارز','رز','rice'],
    ['الذرة','ذره','ذرة شاميه','maize','corn'],
    ['القمح','قمح','wheat'],
    ['الشعير','شعير','barley'],
    ['قصب السكر','قصب','sugarcane'],
    ['بنجر السكر','بنجر','beet'],
    ['البرسيم','برسيم','clover'],
    ['الفول البلدي','فول','فول بلدي','faba','broad bean'],
    ['الفول السوداني','فول سوداني','سوداني','peanut','groundnut'],
    ['العدس','عدس','lentil'],
    ['الحمص','حمص','chickpea'],
    ['السمسم','سمسم','sesame'],
    ['الكتان','كتان','flax'],
    ['دوار الشمس','عباد الشمس','sunflower'],
    ['فول الصويا','صويا','soybean','soya'],
    ['القطن','قطن','cotton'],
    ['الكركديه','كركديه','كركدية','hibiscus'],
    ['النخيل','نخيل','بلح','تمر','date palm'],
    ['الموز','موز','banana'],
    ['العنب','عنب','grape'],
    ['الكرنب','كرنب','ملفوف','cabbage'],
    ['القرنبيط','قرنبيط','قنبيط','cauliflower'],
    ['البروكلي','بروكلي','broccoli'],
    ['اللفت','لفت','turnip'],
    ['الخرشوف','خرشوف','ارضي شوكي','artichoke'],
    ['البطاطس','بطاطس','potato'],
    ['البطاطا','بطاطا','sweet potato','sweetpotato'],
    ['ذبابة الفاكهة','ذباب الفاكهة','fruit fly','ceratitis'],
    ['الندوة المبكرة','البدرية','الندوه المبكره','early blight']
  ];
  function variants(term){
    var t=norm(term), out=[t];
    if(t.length<2) return out;
    SYN.forEach(function(g){
      var hit=false, gs=[];
      g.forEach(function(x){ var nx=norm(x); gs.push(nx);
        if(nx===t || (t.length>=3 && nx.indexOf(t)>-1) || (nx.length>=3 && t.indexOf(nx)>-1)) hit=true; });
      if(hit) gs.forEach(function(nx){ if(out.indexOf(nx)<0) out.push(nx) });
    });
    return out;
  }

  /* ---------- مطابقة تقريبية: أخطاء إملائية + ترتيب كلمات ---------- */
  var VOCAB=null, FUZZ={};
  function addWords(set, str){
    norm(str).split(/[^\u0621-\u064aa-z0-9]+/).forEach(function(w){
      if(w.length>=3) set[w]=1;
      var b=w.replace(/^ال/,'');
      if(b.length>=3) set[b]=1;
    });
  }
  function buildVocab(){
    if(VOCAB) return VOCAB;
    var set={};
    (cache.crops||[]).forEach(function(c){ addWords(set, c.name); });
    (cache.rates||[]).concat(cache.b26||[]).forEach(function(r){
      addWords(set, r.crop); addWords(set, r.pest); addWords(set, r.trade); addWords(set, r.active);
      if(r.__ar) addWords(set, r.__ar);
      (r.__hay||[]).forEach(function(h){ addWords(set, h); });
      (r.__weak||[]).forEach(function(h){ addWords(set, h); });
    });
    (cache.dimgs||[]).forEach(function(d){
      if(d.disease) addWords(set, d.disease);
      (d.aliases||[]).forEach(function(a){ addWords(set, a); });
    });
    (cache.extra||[]).forEach(function(x){
      addWords(set, x.name); if(x.name_en) addWords(set, x.name_en);
      (x.aliases||[]).forEach(function(a){ addWords(set, a); });
    });
    SYN.forEach(function(g){ g.forEach(function(x){ addWords(set, x); }); });
    VOCAB=Object.keys(set);
    return VOCAB;
  }
  /* مسافة تعديل محدودة — بترجع cap+1 لو بعدت أكتر */
  function lev(a, b, cap){
    if(a===b) return 0;
    var la=a.length, lb=b.length;
    if(Math.abs(la-lb)>cap) return cap+1;
    var prev=[], cur=[], i, j;
    for(j=0;j<=lb;j++) prev[j]=j;
    for(i=1;i<=la;i++){
      cur=[i];
      var best=i;
      for(j=1;j<=lb;j++){
        var cost=(a.charAt(i-1)===b.charAt(j-1))?0:1;
        var v=Math.min(prev[j]+1, cur[j-1]+1, prev[j-1]+cost);
        cur[j]=v; if(v<best) best=v;
      }
      if(best>cap) return cap+1;
      prev=cur;
    }
    return prev[lb];
  }
  /* أقرب كلمة في القاموس لكلمة مكتوبة غلط */
  function wordFixes(w){
    var V=buildVocab(), out=[], lim;
    if(w.length<=2) return out;
    if(w.length===3) lim=1;
    else if(w.length<=5) lim=1;
    else lim=2;
    var i, v, d, l1=w.charAt(0), l2=w.charAt(1);
    for(i=0;i<V.length;i++){
      v=V[i];
      if(Math.abs(v.length-w.length)>lim) continue;
      if(v.charAt(0)!==l1 && v.charAt(1)!==l2) continue;
      if(w.length===3 && Math.abs(v.length-w.length)>1) continue;
      d=lev(w, v, lim);
      if(d<=lim) out.push({w:v, d:d});
    }
    out.sort(function(a,b){ return a.d-b.d || b.w.length-a.w.length; });
    return out.slice(0,2).map(function(x){ return x.w; });
  }
  /* جمل بديلة بتصحيح الأخطاء الإملائية (مرة واحدة لكل كلمة بحث) */
  function fuzzyTerms(term){
    var t=norm(term);
    if(!t || t.length<3) return [];
    if(FUZZ[t]) return FUZZ[t];
    var V=buildVocab(), has={};
    for(var i=0;i<V.length;i++) has[V[i]]=1;
    var words=t.split(/\s+/).filter(Boolean), alts=[], changed=false;
    words.forEach(function(w){
      var opts=[w];
      if(!has[w] && !has[w.replace(/^ال/,'')]){
        var fx=wordFixes(w);
        if(fx.length){ fx.forEach(function(f){ opts.push(f); }); changed=true; }
      }
      alts.push(opts);
    });
    var out=[];
    if(changed){
      /* نجرّب تبديل كلمة واحدة بس في كل مرة — أقل ضوضاء */
      for(var k=0;k<words.length;k++){
        for(var m=1;m<alts[k].length;m++){
          var copy=words.slice(); copy[k]=alts[k][m];
          var ph=copy.join(' ');
          if(ph!==t && out.indexOf(ph)<0) out.push(ph);
        }
      }
    }
    FUZZ[t]=out.slice(0,3);
    return FUZZ[t];
  }
  function tokensOf(t){
    return t.split(/\s+/).map(stripAl).filter(function(w){ return w.length>=3 && !NUT_STOP[w]; });
  }
  /* كل الصيغ اللي البحث بيدوّر بيها: الكلمة + المرادفات + التصحيح التقريبي */
  function allVariants(term){
    return variants(term);
  }

  function matchName(name, t, ts){
    var h=norm(name), hs=squash(name);
    if(h===t||hs===ts) return 0;
    if(h.indexOf(t)===0||(ts.length>1&&hs.indexOf(ts)===0)) return 1;
    if(h.indexOf(t)>-1||(ts.length>1&&hs.indexOf(ts)>-1)) return 2;
    return 99;
  }

  /* النتيجة الموحّدة: نفس المكوّنات ونفس الترتيب في الرئيسية والمكتبة ودليل المادة الفعالة */
  function extraMatch(term, limit){
    var t=norm(term), out=[];
    if(!t||t.length<2) return out;
    var vs=allVariants(term);
    (cache.extra||[]).forEach(function(x){
      if(!x||!x.name) return;
      var names=[x.name].concat(x.aliases||[]);
      if(x.name_en) names.push(x.name_en);
      if(x.scientific) names.push(x.scientific);
      names=names.map(norm);
      var best=99;
      names.forEach(function(nm){
        if(!nm) return;
        if(nm===t||vs.indexOf(nm)>-1) best=0;
        else if(nm.indexOf(t)===0||(t.length>=3&&nm.indexOf(t)>-1)) { if(best>1) best=1; }
      });
      if(best<99) out.push({e:x,s:best});
    });
    out.sort(function(a,b){ return a.s-b.s; });
    return out.slice(0, limit||6).map(function(x){ return x.e; });
  }

  /* ===== ملف المحصول: نتيجة واحدة مجمّعة (حشائش/حشرات/أمراض/نيماتودا/أكاروس/نقص عناصر) ===== */
  var dosCache=null, dosLoad=null;
  function loadDossier(){
    if(dosCache) return Promise.resolve(dosCache);
    if(dosLoad) return dosLoad;
    dosLoad=fetch('data/crop-dossier.json').then(function(r){return r.json()}).then(function(d){ dosCache=d||{}; return dosCache; })
      .catch(function(){ dosCache={}; return dosCache; });
    return dosLoad;
  }
  var INTENT_W=/حشايش|حشيشه|حشيش|اعشاب|امراض|مرض|حشرات|حشره|افات|اصابه|مكافحه|اكاروس|نيماتودا|نقص|عناصر/;
  function cropHit(term){
    var t=norm(term), ts=squash(term), best=99, hit=null;
    (cache.crops||[]).forEach(function(c){
      var sc=matchName(c.name,t,ts);
      if(sc===99) allVariants(term).forEach(function(v){ var q=matchName(c.name,norm(v),squash(v)); if(q<sc) sc=q; });
      if(sc<best){ best=sc; hit=c; }
    });
    if(best===99){
      var toks=t.split(' ').filter(function(w){ return w.length>2; });
      (cache.crops||[]).forEach(function(c){
        if(best<=50) return;
        var cn=norm(c.name);
        toks.forEach(function(tk){
          if(cn===tk || cn.indexOf(tk)>-1 || tk.indexOf(cn)>-1){ best=50; hit=c; }
        });
      });
    }
    return best<99?hit:null;
  }
  function needDossier(term){
    var hit=cropHit(term); if(!hit) return false;
    var t=norm(term), cn=norm(hit.name);
    var rest=t.split(' ').filter(function(w){ return w.length>1 && cn.indexOf(w)<0; });
    return rest.length===0 || INTENT_W.test(t);
  }
  var DOS_SEC=[['weeds','الحشائش'],['insects','حشرات'],['fungal','أمراض فطرية'],['nematode','نيماتودا'],['mites','أكاروس'],['nutrients','نقص عناصر']];
  function dosBlock(term){
    if(!dosCache) return null;
    var hit=cropHit(term); if(!hit) return null;
    var d=dosCache[hit.key]; if(!d || !d.sections) return null;
    var counts=[], total=0;
    DOS_SEC.forEach(function(s){ var a=d.sections[s[0]]||[]; if(a.length){ counts.push(a.length+' '+s[1]); total+=a.length; } });
    if(!total) return null;
    var html='<div class="cd-wrap"><div class="cd-head"><h3>ملف '+esc(d.name)+'</h3><span>'+esc(counts.join(' · '))+'</span></div>';
    DOS_SEC.forEach(function(s){
      var arr=(d.sections[s[0]]||[]).slice().sort(function(a,b){ return (b.img?1:0)-(a.img?1:0); });
      if(!arr.length) return;
      html+='<section class="cd-sec"><h4>'+s[1]+' <span>'+arr.length+'</span></h4>';
      arr.forEach(function(it){
        html+='<div class="cd-item">'
          + (it.img? '<img class="cd-img" src="'+esc(it.img)+'" alt="" loading="lazy" decoding="async" onerror="this.remove()">' : '')
          + '<div class="cd-body"><b class="cd-name">'+esc(it.name)+'</b>'
          + (it.latin? '<i class="cd-lat">'+esc(it.latin)+'</i>':'')
          + '<div class="cd-prods">';
        if(it.products && it.products.length){
          it.products.slice(0,6).forEach(function(p){
            html+='<div class="cd-p"><b>'+esc(p.trade)+'</b><span class="cd-act">'+esc(p.active)+(p.ar?' — '+esc(p.ar):'')+'</span><em>'+esc(p.rate||'—')+'</em></div>';
          });
          if(it.products.length>6) html+='<p class="cd-more">+ '+(it.products.length-6)+' مستحضر كمان في دليل المستحضرات</p>';
        } else if(!it.latin){
          html+='<p class="cd-none">مفيش مستحضرات مذكورة له في الجداول</p>';
        }
        html+='</div></div></div>';
      });
      html+='</section>';
    });
    html+='</div>';
    return {html:html, total:total};
  }

  function groupById(id){ var g=null; GROUPS.forEach(function(x){ if(x.id===id) g=x; }); return g; }
  function typeOf(name){
    var n=norm(name), t=n.split(' ').filter(Boolean);
    function has(pats){ return (pats||[]).some(function(p){ var q=norm(p); return q.length<=3 ? t.indexOf(q)>-1 : n.indexOf(q)>-1; }); }
    if(has(['بياض','صدأ','عفن','اعفان','لفحه','لفحة','ذبول','تبقع','انثراكنوز','جرب','تفحم','لطعه','ندوه','قرنفلى','تصمغ','ابيضاض','تجعد','فيروس','بكتيري','نيماتودى'])) return 'disease';
    if(has(['قوارض','فئران','جرذان','الفار','الجرذ'])) return 'animal';
    if(has(['حشائش','السعد','الصامه'])) return 'weeds';
    if(has(['اكاروس','حلم','عنكبوت'])) return 'mites';
    if(has(['نيماتودا'])) return 'nema';
    var ins=groupById('insects');
    if(ins && has(ins.pats)) return 'insects';
    return 'disease';
  }
  function nutrientList(){ return (cache.nuts||[]).slice(); }

  function searchBlock(term, opts){
    opts=opts||{};
    var t=norm(term), ts=squash(term);
    if(t.length<2) return {html:'', total:0};
    var avs=allVariants(term).map(function(v){ return {v:norm(v), s:squash(v)} });
    var note='';
    var prods=rows(term,40), nut=nutrients(term,6), dis=diseases(term,6), grow=growth(term,30);
    extraMatch(term,4).forEach(function(x){ dis.push({name:x.name}); });
    var grp=groupFor(term), gres=null;

    /* المحصول الأول: أول ما تدوّر باسم محصول، تشوف مستحضراته على طول */
    var crops=(cache.crops||[]).map(function(c){
                var sc=matchName(c.name,t,ts);
                if(sc===99) avs.forEach(function(x){ var q=matchName(c.name,x.v,x.s); if(q<sc) sc=q; });
                return {c:c,s:sc};
              })
              .filter(function(x){ return x.s<99 }).sort(function(a,b){ return a.s-b.s }).map(function(x){ return x.c });
    var cropHtml='';
    if(crops.length){
      cropHtml+='<div class="h-group"><h4>محصول <span>'+crops.length+'</span></h4><div class="h-list">';
      crops.slice(0,6).forEach(function(c){
        var pc=0; (cache.rates||[]).forEach(function(r){ if(norm(r.crop)===norm(c.name)) pc++; });
        cropHtml+='<a class="h-item" href="crop.html?c='+encodeURIComponent(c.key)+'"><b>'+esc(c.name)+'</b><span>دليل الزراعة · '+pc+' مستحضر مسجّل عليه</span></a>';
        if(c.key){
          cropHtml+='<a class="h-item" href="products.html?crop='+encodeURIComponent(c.key)+'"><b>كل مستحضرات '+esc(c.name)+'</b><span>الاسم التجاري والمادة الفعالة والمعدل وفترة الأمان ('+pc+')</span></a>';
        }
      });
      cropHtml+='</div></div>';
    }

    var dos=(opts.products!==false && needDossier(term))?dosBlock(term):null;
    gres=(dos||!grp)?null:groupCards(grp);
    var html=(dos?dos.html:'')+cropHtml;
    html+=(gres&&gres.html)?gres.html:'';
    var total=(dos?dos.total:0)+(gres&&gres.count?gres.count:0)+prods.length+nut.length+dis.length+grow.length+crops.length;
    if(dis.length){
      html+='<div class="rate-head"><h3>الأمراض والآفات</h3><span>'+dis.length+' نتيجة</span></div>'+renderDiseases(dis);
    }
    if(nut.length){
      html+='<div class="rate-head"><h3>نقص العناصر</h3><span>'+nut.length+' نتيجة</span></div>'+renderNutrients(nut);
    }
    if(grow.length){
      html+='<div class="rate-head"><h3>منظمات النمو والتحجيم والتزهير</h3><span>'+grow.length+' نتيجة</span></div>'+renderGrowth(grow);
    }
    if(opts.products!==false && prods.length){
      html+='<div class="rate-head"><h3>الأسماء التجارية والمواد الفعالة</h3><span>'+prods.length+' نتيجة</span></div>'+renderRows(prods.slice(0,8));
      if(prods.length>8) html+='<p class="h-more"><a href="products.html?t='+encodeURIComponent(term)+'">شوف الـ'+prods.length+' نتيجة كلها في دليل المستحضرات</a> · <a href="actives.html?a='+encodeURIComponent(term)+'">المادة الفعالة</a></p>';
    }
    if(!dis.length){
      var ph=(pestsList()||[]).map(function(p){
               var sc=matchName(p.name,t,ts);
               if(sc===99) avs.forEach(function(x){ var q=matchName(p.name,x.v,x.s); if(q<sc) sc=q; });
               return {p:p,s:sc};
             })
             .filter(function(x){ return x.s<99 }).sort(function(a,b){ return a.s-b.s||b.p.n-a.p.n }).map(function(x){ return x.p });
      if(ph.length){
        html+='<div class="h-group"><h4>مرض أو آفة <span>'+ph.length+'</span></h4><div class="h-list">';
        ph.slice(0,6).forEach(function(p){
          html+='<a class="h-item" href="diseases.html?d='+encodeURIComponent(p.name)+'"><b>'+esc(p.name)+'</b><span>'+p.n+' اسم تجاري · صورة · المعدل وفترة الأمان</span></a>';
        });
        html+='</div></div>';
        total+=ph.length;
      }
    }
    /* مفيش نتايج خالص: نجرّب تصحيح الأخطاء الإملائية وندوّر تاني */
    if(!total && !opts.__noFuzzy){
      var alts=fuzzyTerms(term);
      var bestAlt=null, bestN=0;
      for(var i=0;i<alts.length;i++){
        var alt=searchBlock(alts[i], {products:opts.products, __noFuzzy:true});
        if(alt && alt.total>bestN){ bestAlt=alt; bestN=alt.total; bestAlt.corrected=alts[i]; }
      }
      if(bestAlt){
        bestAlt.note='\u0645\u0641\u064a\u0634 \u0646\u062a\u0627\u064a\u062c \u0628\u0627\u0644\u0643\u062a\u0627\u0628\u0629 \u062f\u064a \u2014 \u062f\u064a \u0646\u062a\u0627\u064a\u062c \u00ab'+bestAlt.corrected+'\u00bb';
        bestAlt.html='<div style="background:#fdf5e3;border:1px solid #f0dcae;border-radius:10px;padding:9px 11px;margin:8px 0;font-size:12px;font-weight:800;color:#8a6413;line-height:1.8">'
          + '\u0645\u0641\u064a\u0634 \u0646\u062a\u0627\u064a\u062c \u0628\u0627\u0644\u0643\u062a\u0627\u0628\u0629 \u062f\u064a \u2014 \u062f\u064a \u0646\u062a\u0627\u064a\u062c \u00ab' + esc(bestAlt.corrected) + '\u00bb</div>' + bestAlt.html;
        return bestAlt;
      }
    }
    return {html:html, total:total, note:note};
  }

  /* ربط أي خانة بحث بالنتيجة الموحّدة (تحديث فوري أثناء البياناتة) */
  function syncHeaderOffset(){
    var h=document.querySelector('header');
    if(!h) return;
    var px=Math.round(h.getBoundingClientRect().height);
    if(px>0) document.documentElement.style.setProperty('--hdr-h', px+'px');
  }
  function bindSearch(o){
    var q=o.input, st=o.status, res=o.results, cl=o.clear, box=o.box, timer=null;
    if(!q) return null;
    syncHeaderOffset();
    window.addEventListener('resize',syncHeaderOffset);
    window.addEventListener('load',syncHeaderOffset);
    function show(){
      var term=q.value.trim();
      if(cl) cl.hidden=!term;
      if(norm(term).length<2){
        if(res) res.innerHTML=''; if(box) box.hidden=true;
        if(st) st.textContent=o.hint||'اكتب حرفين على الأقل — عربي أو إنجليزي.';
        if(o.onEmpty) o.onEmpty(term);
        return;
      }
      if(!cache.ready){ if(st) st.textContent='بجهّز البيانات…'; return; }
      if(!dosCache && needDossier(term)){ loadDossier().then(show); }
      var b=searchBlock(term,o.opts||{});
      if(res) res.innerHTML=b.html;
      if(box) box.hidden=!b.html;
      if(st) st.textContent = b.total? (b.total+' نتيجة'+(b.note?' \u00b7 '+b.note:'')) : 'مفيش نتايج. جرّب اسم تاني.';
      if(o.onResults) o.onResults(term,b);
    }
    function kick(){ clearTimeout(timer); timer=setTimeout(show,110); }
    q.addEventListener('input',kick);
    q.addEventListener('keydown',function(e){ if(e.key==='Escape'){ q.value=''; show(); } });
    if(cl) cl.addEventListener('click',function(){ q.value=''; show(); q.focus(); });
    load().then(function(){
      var pre=o.prefill;
      if(pre===undefined) pre=new URLSearchParams(location.search).get(o.param||'');
      if(pre) q.value=pre;
      show();
    }).catch(function(){ if(st) st.textContent='مش قادر أحمّل بيانات البحث. جرّب تحديث الصفحة.'; });
    return {show:show};
  }

  window.AgroSearch={ norm:norm, loadDossier:loadDossier, needDossier:needDossier, cropHit:cropHit, dosBlock:dosBlock, squash:squash, load:load, rows:rows, variants:variants, allVariants:allVariants, fuzzyTerms:fuzzyTerms, renderRows:renderRows, nutrients:nutrients, renderNutrients:renderNutrients, diseases:diseases, renderDiseases:renderDiseases, groupFor:groupFor, groupCards:groupCards, diseaseIndex:diseaseIndex, pests:pestsList, pestIndex:pestIndex, pestFind:pestFind, extraMatch:extraMatch, typeOf:typeOf, nutrientList:nutrientList, pdfHref:pdfHref, esc:esc, syncHeaderOffset:syncHeaderOffset, growth:growth, renderGrowth:renderGrowth, searchBlock:searchBlock, bindSearch:bindSearch };
})();
