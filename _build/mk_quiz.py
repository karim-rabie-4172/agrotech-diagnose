#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build quiz.html (امتحن نفسك) + data/quiz-pool.json from data/disease-images.json.

Pool = one entry per library image that exists on disk:
  {i: img path, d: disease (Arabic), a: [aliases], c: crop (Arabic), u: page url,
   s: "pdf, page" source string}
No invented data: only names/images/pages that exist in the repo.
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V = '255'

def norm(s):
    s = str(s)
    s = re.sub(r'[\u064B-\u0652\u0670]', '', s)
    s = s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ة', 'ه').replace('ى', 'ي')
    s = re.sub(r'^ال', '', s.strip())
    return re.sub(r'\s+', ' ', s).strip()

imgs = json.load(open(os.path.join(ROOT, 'data/disease-images.json'), encoding='utf-8'))
pages = json.load(open(os.path.join(ROOT, '_build/seo/pages.json'), encoding='utf-8'))

dmap, cmap = {}, {}
for x in pages:
    if x.get('type') == 'disease':
        dmap.setdefault((norm(x['crop']), norm(x['disease'])), x)
    elif x.get('type') == 'crop':
        cmap.setdefault(norm(x['crop']), x)

pool, seen, missing_img, no_page = [], set(), [], []
for it in imgs:
    img = it.get('img') or ''
    bare = img.split('?')[0]
    if not bare or not os.path.exists(os.path.join(ROOT, bare)):
        missing_img.append(img)
        continue
    key = (norm(it['crop']), norm(it['disease']), bare)
    if key in seen:
        continue
    seen.add(key)
    dp = dmap.get((norm(it['crop']), norm(it['disease'])))
    if dp:
        url = dp['file']
    else:
        cp = cmap.get(norm(it['crop']))
        url = cp['file'] if cp else 'diseases-index.html'
        no_page.append((it['crop'], it['disease']))
    src = ''
    if it.get('file'):
        src = it['file'] + ((' — صفحة %s' % it['page']) if it.get('page') else '')
    pool.append({
        'i': bare + '?v=' + V,
        'd': it['disease'],
        'a': [a for a in (it.get('aliases') or []) if a and a != it['disease']],
        'c': it['crop'],
        'u': url,
        's': src,
    })

pool.sort(key=lambda x: (x['c'], x['d']))
crops = sorted({p['c'] for p in pool})
json.dump({'v': V, 'crops': crops, 'items': pool},
          open(os.path.join(ROOT, 'data/quiz-pool.json'), 'w', encoding='utf-8'),
          ensure_ascii=False, separators=(',', ':'))

print('pool', len(pool), 'crops', len(crops), 'no disease page', len(no_page), 'missing img', len(missing_img))
for m in missing_img[:10]:
    print('  MISSING', m)

HTML = r'''<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>امتحن نفسك — كويز صور أمراض وآفات المحاصيل | أجرو تيك</title>
<meta name="description" content="كويز من صور مكتبة أجرو تيك: شوف صورة الإصابة واختار اسم المرض أو المحصول من ٤ اختيارات، وتشوف الإجابة الصح مع صفحة المصدر.">
<link rel="canonical" href="https://karim-rabie-4172.github.io/agrotech-diagnose/quiz.html">
<meta name="theme-color" content="#0b2e22">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="أجرو تيك">
<link rel="manifest" href="/agrotech-diagnose/manifest.json">
<link rel="icon" href="/agrotech-diagnose/icons/agrotech-icon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/agrotech-diagnose/icons/agrotech-icon.svg">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="styles.css?v=__V__">
<script>if("serviceWorker" in navigator){window.addEventListener("load",()=>navigator.serviceWorker.register("/agrotech-diagnose/sw.js").catch(()=>{}));}</script>
<style>
.qz-card{background:#fff;border:1px solid #e2e6df;border-radius:16px;padding:14px;margin:14px 0}
.qz-img{width:100%;max-height:340px;object-fit:contain;background:#0b2e22;border-radius:12px;display:block}
.qz-q{font-size:17px;font-weight:900;margin:14px 0 10px;color:#0b2e22}
.qz-opt{display:block;width:100%;text-align:right;background:#f6f8f5;border:1.5px solid #dfe5dc;border-radius:12px;padding:13px 14px;font:inherit;font-size:15px;font-weight:700;color:#0b2e22;margin:8px 0;cursor:pointer}
.qz-opt:active{transform:scale(.99)}
.qz-opt.ok{background:#e6f6ec;border-color:#2f9e5b;color:#14663a}
.qz-opt.bad{background:#fdeaea;border-color:#c8392f;color:#8e1f18}
.qz-opt:disabled{cursor:default}
.qz-fb{border-radius:12px;padding:12px 14px;font-size:14px;line-height:1.9;margin-top:10px}
.qz-fb.ok{background:#e6f6ec;border:1px solid #b7e3c6}
.qz-fb.bad{background:#fdeaea;border:1px solid #f3c2be}
.qz-fb b{color:#0b2e22}
.qz-bar{height:8px;background:#e8ece5;border-radius:99px;overflow:hidden;margin:6px 0 4px}
.qz-bar span{display:block;height:100%;background:#2f9e5b;width:0;transition:width .25s}
.qz-meta{display:flex;justify-content:space-between;font-size:12.5px;color:#5d6b5f;font-weight:700}
.qz-mode{display:flex;gap:8px;flex-wrap:wrap;margin:12px 0}
.qz-mode button{flex:1 1 45%;min-width:150px;background:#fff;border:1.5px solid #cfd8cd;border-radius:12px;padding:14px 12px;font:inherit;font-weight:800;color:#0b2e22;cursor:pointer}
.qz-mode button.on{background:#0b2e22;border-color:#0b2e22;color:#fff}
.qz-start{display:block;width:100%;background:#0b2e22;color:#fff;border:0;border-radius:12px;padding:15px;font:inherit;font-size:16px;font-weight:900;cursor:pointer;margin-top:6px}
.qz-next{display:block;width:100%;background:#c9a227;color:#1c1a10;border:0;border-radius:12px;padding:14px;font:inherit;font-size:15px;font-weight:900;cursor:pointer;margin-top:10px}
.qz-score{font-size:40px;font-weight:900;color:#0b2e22;text-align:center;line-height:1.1}
.qz-score small{display:block;font-size:13px;font-weight:700;color:#5d6b5f;margin-top:4px}
.qz-rev{border-top:1px dashed #dfe5dc;padding:10px 0;font-size:13.5px;line-height:1.9}
.qz-rev img{width:64px;height:64px;object-fit:cover;border-radius:8px;float:left;margin-inline-end:10px;background:#0b2e22}
.qz-note{font-size:12.5px;color:#5d6b5f;line-height:1.9;margin-top:10px}
.qz-zoom{position:fixed;inset:0;background:rgba(6,20,15,.94);z-index:99;display:none;align-items:center;justify-content:center;padding:16px}
.qz-zoom img{max-width:100%;max-height:92vh;border-radius:10px}
</style>
</head>
<body>

<header>
  <div class="wrap nav">
    <a class="brand" href="index.html?v=__V__">
      <span class="brand-mark"><svg viewBox="0 0 24 24" stroke-linecap="round" stroke-linejoin="round"><path d="M12 21V11"/><path d="M12 14c-3 0-5-1.8-5-4.5C10 9.5 12 11 12 14z"/><path d="M12 16c3 0 5-1.8 5-4.5C14 11.5 12 13 12 16z"/><path d="M8 21h8"/></svg></span>
      <span class="brand-text">أجرو تيك<span>للتنمية الزراعية</span></span>
    </a>
    <div class="nav-right">
      <a class="nav-cam" href="camera.html?v=__V__"><svg viewBox="0 0 24 24" stroke-linecap="round" stroke-linejoin="round"><path d="M4 8h3l1.6-2.2h6.8L17 8h3v11H4z"/><circle cx="12" cy="13" r="3.4"/></svg><span>شخّص بالكاميرا</span></a>
      <a class="nav-cta" href="gallery.html?v=__V__">المعرض</a>
      <a class="nav-cta" href="index.html?v=__V__#contact">تواصل معنا</a>
<span class="nav-quick"><a href="today.html?v=__V__">النهاردة</a><a href="rotation.html?v=__V__">الدورة الزراعية</a><a href="reports.html?v=__V__">البلاغات</a><a href="myfarm.html?v=__V__">مزرعتي</a><a href="weeds.html?v=__V__">الحشائش</a><a href="about.html?v=__V__">CV</a><a href="banned.html?v=__V__">الممنوعات</a><a href="audio.html?v=__V__">الصوتيات</a><a href="sources.html?v=__V__">المصادر</a></span>
            <button class="read-btn" id="read-toggle" type="button" aria-pressed="false" title="وضع قراءة مريح" aria-label="وضع قراءة مريح">أ+</button>
    </div>
  </div>
</header>

<div class="page-hero"><div class="wrap">
  <p class="kicker">امتحن نفسك</p>
  <h1>شوف الصورة واختار الإجابة</h1>
  <p>أسئلة من صور مكتبة أجرو تيك نفسها (من صفحات الكتاب). كل إجابة بتفتحلك صفحة المرض أو الآفة بمصدرها.</p>
  <div class="crop-index"><a href="gallery.html?v=__V__">مكتبة الصور</a><a href="diseases.html?v=__V__">الأمراض</a><a href="diagnose.html?v=__V__">شخّص</a></div>
</div></div>

<section class="library-page"><div class="wrap">
  <div id="qz-root">
    <div class="qz-card">
      <div class="qz-q" style="margin-top:0">١٠ أسئلة — اختار نوع السؤال</div>
      <div class="qz-mode" id="qz-mode">
        <button type="button" data-mode="disease" class="on">اسم المرض / الآفة</button>
        <button type="button" data-mode="crop">اسم المحصول</button>
      </div>
      <button class="qz-start" id="qz-start" type="button">ابدأ الامتحان</button>
      <p class="qz-note">الصور من مكتبة الأجرو تيك المولّدة من صفحات الكتاب، وكل سؤال بيعرض المصدر (الملف والصفحة) بعد الإجابة. مفيش نسب ثقة ولا تخمين: الإجابة الصح هي اسم المرض أو المحصول المسجل في المكتبة للصورة دي.</p>
    </div>
  </div>
</div></section>

<div class="qz-zoom" id="qz-zoom"><img alt="صورة مكبّرة" id="qz-zoom-img"></div>

<script src="js/defs.js?v=__V__"></script>
<script>
(function(){
  var POOL=null, N=10, mode='disease', qs=[], idx=0, score=0, wrong=[], answered=false;
  var root=document.getElementById('qz-root');
  function el(t,c,h){var e=document.createElement(t); if(c)e.className=c; if(h!=null)e.innerHTML=h; return e;}
  function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(m){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[m];});}
  function rnd(n){return Math.floor(Math.random()*n);}
  function shuffle(a){for(var i=a.length-1;i>0;i--){var j=rnd(i+1),t=a[i];a[i]=a[j];a[j]=t;} return a;}

  fetch('data/quiz-pool.json?v=__V__').then(function(r){return r.json();}).then(function(d){
    POOL=d; bindMode();
  }).catch(function(){
    root.innerHTML='<div class="qz-card">مش قادر أحمّل بيانات الكويز دلوقتي. جرّب تحدّث الصفحة، ولو كملت جرّب من نت.</div>';
  });

  function bindMode(){
    var mb=document.querySelectorAll('#qz-mode button');
    for(var i=0;i<mb.length;i++){
      mb[i].onclick=function(){
        for(var j=0;j<mb.length;j++) mb[j].classList.remove('on');
        this.classList.add('on'); mode=this.getAttribute('data-mode');
      };
    }
    document.getElementById('qz-start').onclick=start;
  }

  function start(){
    var items=POOL.items.slice();
    // one question per disease+crop so the same picture never repeats
    var seen={}, uniq=[];
    shuffle(items);
    for(var i=0;i<items.length;i++){
      var k=items[i].c+'|'+items[i].d;
      if(seen[k]) continue; seen[k]=1; uniq.push(items[i]);
    }
    qs=uniq.slice(0,N);
    idx=0; score=0; wrong=[]; answered=false;
    render();
  }

  function optionsFor(item){
    var key=(mode==='crop')?'c':'d';
    var right=item[key], out=[right];
    var same=POOL.items.filter(function(x){return x[key]!==right && (mode==='crop'? true : x.c===item.c);});
    if(mode==='disease' && same.length<3){
      same=same.concat(POOL.items.filter(function(x){return x[key]!==right;}));
    }
    shuffle(same);
    for(var i=0;i<same.length && out.length<4;i++){
      if(out.indexOf(same[i][key])<0) out.push(same[i][key]);
    }
    // crop mode: distractors must be real crops
    if(mode==='crop'){
      out=out.slice(0,4);
      var all=POOL.crops.slice();
      shuffle(all);
      for(var j=0;j<all.length && out.length<4;j++){ if(out.indexOf(all[j])<0) out.push(all[j]); }
    }
    return shuffle(out);
  }

  function render(){
    if(idx>=qs.length) return results();
    answered=false;
    var it=qs[idx], opts=optionsFor(it);
    root.innerHTML='';
    var card=el('div','qz-card');
    var bar=el('div','qz-bar'); bar.appendChild(el('span',null,'')).style.width='0%';
    var meta=el('div','qz-meta');
    meta.innerHTML='<span>سؤال '+(idx+1)+' من '+qs.length+'</span><span>صح: '+score+'</span>';
    card.appendChild(meta); card.appendChild(bar);
    var im=el('img','qz-img'); im.src=it.i; im.alt='صورة الإصابة — '+esc(it.c); im.loading='eager';
    im.onclick=function(){document.getElementById('qz-zoom-img').src=it.i;document.getElementById('qz-zoom').style.display='flex';};
    card.appendChild(im);
    var q=el('div','qz-q', mode==='crop' ? 'الصورة دي بتاعة أنهي محصول؟' : 'الإصابة اللي في الصورة اسمها إيه؟');
    card.appendChild(q);
    var box=el('div','qz-opts');
    opts.forEach(function(o){
      var b=el('button','qz-opt',esc(o)); b.type='button';
      b.onclick=function(){ answer(b,o,it,box); };
      box.appendChild(b);
    });
    card.appendChild(box);
    card.appendChild(el('div','qz-fb-slot'));
    root.appendChild(card);
    bar.firstChild.style.width=((idx)/qs.length*100)+'%';
    window.scrollTo({top:0,behavior:'smooth'});
  }

  function answer(btn,choice,it,box){
    if(answered) return; answered=true;
    var right=(mode==='crop')? it.c : it.d;
    var ok=(choice===right);
    var btns=box.querySelectorAll('button');
    for(var i=0;i<btns.length;i++){
      btns[i].disabled=true;
      if(btns[i].textContent===right) btns[i].classList.add('ok');
    }
    if(!ok){ btn.classList.add('bad'); wrong.push(it); } else { score++; }
    var fb=el('div','qz-fb '+(ok?'ok':'bad'));
    var html='<b>'+(ok?'صح':'مش صح')+'</b> — الإجابة: <b>'+esc(right)+'</b>';
    if(mode!=='crop') html+=' <span style="color:#5d6b5f">(محصول: '+esc(it.c)+')</span>';
    else html+=' <span style="color:#5d6b5f">(المرض في الصورة: '+esc(it.d)+')</span>';
    if(it.a && it.a.length) html+='<br>كمان بيتسما: '+esc(it.a.join(' / '));
    if(it.s) html+='<br>المصدر: '+esc(it.s);
    html+='<br><a href="'+esc(it.u)+'" style="font-weight:800;color:#14663a">افتح صفحة '+(mode==='crop'?'المحصول':'المرض')+' ←</a>';
    fb.innerHTML=html;
    box.parentNode.insertBefore(fb,box.nextSibling);
    var meta=document.querySelector('.qz-meta');
    if(meta) meta.innerHTML='<span>سؤال '+(idx+1)+' من '+qs.length+'</span><span>صح: '+score+'</span>';
    var bar=document.querySelector('.qz-bar span'); if(bar) bar.style.width=((idx+1)/qs.length*100)+'%';
    var nx=el('button','qz-next', idx+1<qs.length?'السؤال اللي بعده':'النتيجة');
    nx.type='button'; nx.onclick=function(){ idx++; render(); };
    fb.appendChild(nx);
    nx.scrollIntoView({block:'center',behavior:'smooth'});
  }

  function results(){
    root.innerHTML='';
    var card=el('div','qz-card');
    var pct=Math.round(score/qs.length*100);
    card.appendChild(el('div','qz-score','صح '+score+' من '+qs.length+'<small>'+pct+'% من الأسئلة</small>'));
    var msg = score===qs.length ? 'كل الإجابات صح — محترم.' : (score>=qs.length*0.7 ? 'مستوى كويس. راجع اللي غلط تحت.' : 'راجع الصور اللي غلطت فيها من اللينكات.');
    card.appendChild(el('p','qz-note',msg));
    if(wrong.length){
      var h=el('div',null,'<div style="font-weight:900;margin:12px 0 4px">اللي غلطت فيه</div>');
      wrong.forEach(function(it){
        var d=el('div','qz-rev','<img src="'+esc(it.i)+'" alt=""><b>'+esc(it.d)+'</b> — '+esc(it.c)+
          (it.s?'<br><span style="color:#5d6b5f">'+esc(it.s)+'</span>':'')+
          '<br><a href="'+esc(it.u)+'" style="font-weight:800;color:#14663a">صفحة التفاصيل ←</a>');
        h.appendChild(d);
      });
      card.appendChild(h);
    }
    var again=el('button','qz-start','جرّب تاني (١٠ أسئلة جديدة)'); again.type='button';
    again.onclick=function(){ start(); };
    card.appendChild(again);
    var gal=el('a','qz-next','اتفرج على مكتبة الصور'); gal.href='gallery.html?v=__V__'; gal.style.textAlign='center'; gal.style.textDecoration='none'; gal.style.display='block';
    card.appendChild(gal);
    card.appendChild(el('p','qz-note','الأسئلة بتتغير كل مرة من '+POOL.items.length+' صورة في المكتبة. مفيش نسبة ثقة مخترعة هنا: يا إجابتك مطابقة للاسم المسجل في المكتبة يا لأ.'));
    root.appendChild(card);
    window.scrollTo({top:0,behavior:'smooth'});
  }

  document.getElementById('qz-zoom').onclick=function(){ this.style.display='none'; };
})();
</script>
<script src="js/site-widgets.js?v=__V__" defer></script>
</body>
</html>
'''
html = HTML.replace('__V__', V)
open(os.path.join(ROOT, 'quiz.html'), 'w', encoding='utf-8').write(html)
print('wrote quiz.html', len(html))
