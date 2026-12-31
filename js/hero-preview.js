/* بريفيو هيرو الرئيسية الجديد — صفحة /home-preview بس. مش بيلمس اللايف. */
(function () {
  'use strict';
  var CSS = [
    '.hpx-hero{position:relative;padding:18px 16px 22px;border-radius:0;overflow:visible}',
    '.hpx-bg{position:absolute;inset:0;z-index:0;background:url(/images/heroes/wheat-opt.jpg) center 38%/cover no-repeat;filter:brightness(1.04) saturate(1.05)}',
    '.hpx-bg:after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,rgba(5,28,18,.72) 0%,rgba(5,28,18,.42) 45%,rgba(5,28,18,.16) 100%)}',
    '.hpx-wrap{position:relative;z-index:1}',
    '.hpx-txt{text-align:right!important;background:rgba(255,255,255,.15)!important;border:1px solid rgba(255,255,255,.38)!important;border-radius:22px!important;padding:16px 14px 18px!important;backdrop-filter:blur(13px) saturate(1.15)!important;-webkit-backdrop-filter:blur(13px) saturate(1.15)!important;box-shadow:0 20px 44px -30px rgba(0,0,0,.9),inset 0 1px 0 rgba(255,255,255,.5)!important}',
    '.hpx-badge{align-self:flex-start}',
    '.hpx-swoosh{display:none;width:min(84vw,400px);height:14px;margin:2px 0 0 auto}',
    '.hpx-wrap{max-width:1180px;margin:0 auto;position:relative;display:grid;grid-template-columns:1fr;gap:14px;width:100%}',
    '.hpx-badge{display:inline-flex;align-items:center;gap:7px;padding:7px 13px;border-radius:999px;background:rgba(255,255,255,.18);border:1px solid rgba(255,255,255,.42);backdrop-filter:blur(12px) saturate(1.15);-webkit-backdrop-filter:blur(12px) saturate(1.15);color:#fff;font-size:12px;font-weight:800;box-shadow:0 8px 22px -14px rgba(0,0,0,.8),inset 0 1px 0 rgba(255,255,255,.5)}',
    '.hpx-badge svg{width:15px;height:15px;stroke:#7BD86A;fill:none;stroke-width:2}',
    '.hpx-wm{display:block;width:min(90vw,340px);height:auto;margin:6px 0 0 auto;filter:drop-shadow(0 6px 18px rgba(0,0,0,.55))}',
    '.hpx-h2{margin:10px 0 0!important;text-align:right!important;color:#fff!important;-webkit-text-fill-color:#fff!important;font-size:clamp(22px,6.4vw,38px)!important;font-weight:900!important;line-height:1.3!important;text-shadow:0 3px 16px rgba(0,0,0,.55)}',
    '.hpx-h2 em{display:block!important;font-style:normal!important;color:#FF8A1F!important;-webkit-text-fill-color:#FF8A1F!important;font-size:1em!important;line-height:1.3!important;margin-top:4px!important;text-shadow:0 3px 14px rgba(0,0,0,.6)}',
    '.hero .hpx-wrap .hpx-h2 em .hpx-or{color:#FF8A1F!important;-webkit-text-fill-color:#FF8A1F!important;text-shadow:0 3px 14px rgba(0,0,0,.6)!important;display:inline-block!important;font-size:clamp(20px,5.6vw,34px)!important;font-weight:900!important;line-height:1.35!important}',
    '.hpx-sub{margin:12px 0 0;text-align:right;color:#fff;font-size:14.5px;line-height:1.9;font-weight:600;max-width:560px;text-shadow:0 2px 12px rgba(0,0,0,.75)}',
    '.hpx-btns{display:flex;gap:10px;margin:16px 0 0;flex-wrap:wrap}',
    '.hpx-btns a{flex:1 1 46%;min-width:150px;height:54px;border-radius:15px;display:inline-flex;align-items:center;justify-content:center;gap:8px;font-size:14.5px;font-weight:900;text-decoration:none}',
    '.hpx-b1{background:linear-gradient(180deg,#F98A2B,#EF6C00);color:#fff;box-shadow:0 14px 26px -16px rgba(239,108,0,.95)}',
    '.hpx-b2{background:rgba(255,255,255,.16);border:1px solid rgba(255,255,255,.45);color:#fff;backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px)}',
    '.hpx-btns svg{width:17px;height:17px;stroke:currentColor;fill:none;stroke-width:2.2}',
    '.hpx-proof{display:flex;align-items:center;gap:8px;margin:14px 0 0;justify-content:flex-start;flex-wrap:wrap}',
    '.hpx-av{display:flex}',
    '.hpx-av img{width:26px;height:26px;border-radius:50%;object-fit:cover;border:2px solid rgba(255,255,255,.75);margin-left:-8px}',
    '.hpx-av img:first-child{margin-left:0}',
    '.hpx-pf{color:#fff;font-size:12.5px;font-weight:800;text-shadow:0 2px 10px rgba(0,0,0,.7)}',
    '.hpx-pf b{color:#F5720B;font-size:14px}',
    '.hpx-stars{color:#FFB020;font-size:13px;letter-spacing:2px;text-shadow:0 2px 8px rgba(0,0,0,.6)}',
    '.hpx-diag{order:2;background:rgba(255,255,255,.20);border:1px solid rgba(255,255,255,.46);border-radius:18px;padding:10px;backdrop-filter:blur(14px) saturate(1.15);-webkit-backdrop-filter:blur(14px) saturate(1.15);box-shadow:0 18px 40px -26px rgba(0,0,0,.9),inset 0 1px 0 rgba(255,255,255,.55);max-width:330px;width:100%}',
    '.hpx-dhead{display:flex;align-items:center;justify-content:space-between;gap:8px}',
    '.hpx-ok{display:inline-flex;align-items:center;gap:5px;background:rgba(76,175,80,.92);color:#fff;font-size:10.5px;font-weight:900;padding:4px 9px;border-radius:999px}',
    '.hpx-dt{color:#0d3b23;font-size:12px;font-weight:900;background:rgba(255,255,255,.85);padding:4px 9px;border-radius:999px}',
    '.hpx-dimg{display:block;width:100%;height:112px;object-fit:cover;border-radius:12px;margin:8px 0 0}',
    '.hpx-dname{color:#fff;font-size:13.5px;font-weight:900;margin:8px 0 0;text-shadow:0 2px 8px rgba(0,0,0,.6)}',
    '.hpx-bar{height:7px;border-radius:99px;background:rgba(255,255,255,.35);margin:8px 0 0;overflow:hidden}',
    '.hpx-bar i{display:block;height:100%;width:98%;background:linear-gradient(90deg,#7BD86A,#3FA34D)}',
    '.hpx-dl{display:flex;justify-content:space-between;color:#fff;font-size:10.5px;font-weight:800;margin:5px 0 0}',
    '.hpx-cta{display:flex;align-items:center;justify-content:center;gap:7px;height:40px;border-radius:11px;margin:9px 0 0;background:linear-gradient(180deg,#4CAF50,#2E7D32);color:#fff;font-size:12.5px;font-weight:900;text-decoration:none;box-shadow:0 10px 20px -14px rgba(0,0,0,.9)}',
    '.hpx-cta svg{width:15px;height:15px;stroke:#fff;fill:none;stroke-width:2.4}',
    '.hpx-chip{display:inline-flex;align-items:center;gap:6px;padding:8px 12px;border-radius:999px;background:rgba(255,255,255,.18);border:1px solid rgba(255,255,255,.44);backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px);color:#fff;font-size:11.5px;font-weight:800;margin:0 auto;box-shadow:inset 0 1px 0 rgba(255,255,255,.45)}',
    '.hpx-chip svg{width:14px;height:14px;stroke:#7BD86A;fill:none;stroke-width:2}',
    '.hpx-cards{order:3;display:grid;grid-template-columns:1fr;gap:10px}',
    '.hpx-card{background:rgba(255,255,255,.20);border:1px solid rgba(255,255,255,.46);border-radius:16px;padding:14px;backdrop-filter:blur(14px) saturate(1.15);-webkit-backdrop-filter:blur(14px) saturate(1.15);box-shadow:0 16px 34px -26px rgba(0,0,0,.9),inset 0 1px 0 rgba(255,255,255,.55);text-align:right}',
    '.hpx-ico{width:38px;height:38px;border-radius:50%;display:inline-flex;align-items:center;justify-content:center;background:linear-gradient(180deg,#4CAF50,#2E7D32);box-shadow:0 8px 18px -12px rgba(0,0,0,.9)}',
    '.hpx-ico svg{width:19px;height:19px;stroke:#fff;fill:none;stroke-width:2.2}',
    '.hpx-card h3{margin:9px 0 0;color:#fff;font-size:15px;font-weight:900;text-shadow:0 2px 10px rgba(0,0,0,.65)}',
    '.hpx-card p{margin:5px 0 0;color:rgba(255,255,255,.95);font-size:12px;line-height:1.75;font-weight:600;text-shadow:0 1px 8px rgba(0,0,0,.6)}',
    '@media(min-width:900px){',
    '.hpx-wrap{grid-template-columns:1.05fr .95fr;grid-template-areas:"diag text" "cards cards";align-items:start;gap:18px 24px}',
    '.hpx-txt{grid-area:text}',
    '.hpx-diag{grid-area:diag;max-width:none;margin-top:6px}',
    '.hpx-cards{grid-area:cards;grid-template-columns:repeat(3,1fr);margin-top:6px}',
    '.hpx-wm{width:min(44vw,640px);max-width:none;margin-right:0}',
    '.hpx-txt{width:min(48vw,700px)}',
    '.hpx-h2,.hpx-sub{text-align:right}',
    '.hpx-btns a{flex:0 1 auto;min-width:200px}',
    '.hpx-dimg{height:170px}',
    '}'
  ].join('');

  var IMG = {
    bg: '/images/hero-home.webp',
    wm: '/images/brand/gharsa-wordmark-mock.png',
    leaf: '/images/heroes/cotton-opt.jpg',
    av: ['/images/brand/kareem-avatar.png', '/images/brand/kareem-face-2026.png', '/images/brand/kareem-portrait-2026.webp']
  };

  function el(tag, cls, html) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (html != null) e.innerHTML = html;
    return e;
  }

  function build() {
    var heroIn = document.querySelector('.hero .hero-in') || document.querySelector('.hero-in');
    if (!heroIn || document.querySelector('.hpx-wrap')) return;

    if (!document.getElementById('hpx-css')) {
      var st = document.createElement('style');
      st.id = 'hpx-css';
      st.textContent = CSS;
      document.head.appendChild(st);
    }

    /* الخلفية: صورة حقل واضحة */
    var hero = document.querySelector('.hero');

    if (hero && !document.querySelector('.hpx-bg')) {
      var bg = el('div', 'hpx-bg');
      hero.style.setProperty('position', 'relative', 'important');
      hero.appendChild(bg);
    }

    /* نخفي عناصر الهيرو القديمة على صفحة البريفيو بس (المحتوى باقي في الـDOM) */
    var km = document.querySelector('.hero-in > .kmark');
    if (km) km.style.setProperty('display', 'none', 'important');
    var oldTxt = document.querySelector('.hero .hero-txt');
    if (oldTxt) oldTxt.style.setProperty('display', 'none', 'important');
    var oldPh = document.querySelector('.hero .hero-ph');
    if (oldPh) oldPh.style.setProperty('display', 'none', 'important');

    heroIn.style.setProperty('display', 'block', 'important');
    heroIn.style.setProperty('width', '100%', 'important');
    heroIn.style.setProperty('max-width', 'none', 'important');

    var wrap = el('div', 'hpx-wrap');

    var txt = el('div', 'hpx-txt');

    var badge = el('span', 'hpx-badge');
    badge.innerHTML = '<svg viewBox="0 0 24 24"><path d="M12 21c0-6 3-10 9-11 0 7-4 11-9 11Z"/><path d="M12 21C12 15 9 11 3 10c0 7 4 11 9 11Z"/></svg>حلول ذكية لصحة المحصول';
    txt.appendChild(badge);

    var wm = el('img', 'hpx-wm');
    wm.src = IMG.wm + '?v=4';
    wm.alt = 'غرسة';
    wm.style.setProperty('filter', 'drop-shadow(0 6px 18px rgba(0,0,0,.6))', 'important');
    txt.appendChild(wm);
    var sw = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    sw.setAttribute('class', 'hpx-swoosh');
    sw.setAttribute('viewBox', '0 0 300 18');
    var swp = document.createElementNS('http://www.w3.org/2000/svg', 'path');
    swp.setAttribute('d', 'M8 13 C 95 2, 205 2, 292 11');
    swp.setAttribute('stroke', '#3FA34D');
    swp.setAttribute('stroke-width', '6');
    swp.setAttribute('fill', 'none');
    swp.setAttribute('stroke-linecap', 'round');
    sw.appendChild(swp);
    txt.appendChild(sw);

    var h2 = el('h2', 'hpx-h2', 'من الغَرض…<em><span class="hpx-or">إلى العلاج الصحيح</span></em>');
    var emEl = h2.querySelector('em');
    if (emEl) {
      emEl.style.setProperty('color', '#FF8A1F', 'important');
      emEl.style.setProperty('-webkit-text-fill-color', '#FF8A1F', 'important');
      emEl.style.setProperty('font-size', '1em', 'important');
      emEl.style.setProperty('display', 'block', 'important');
      emEl.style.setProperty('font-style', 'normal', 'important');
      emEl.style.setProperty('margin-top', '4px', 'important');
      emEl.style.setProperty('line-height', '1.3', 'important');
      emEl.style.setProperty('text-shadow', '0 3px 14px rgba(0,0,0,.6)', 'important');
    }
    txt.appendChild(h2);

    var sub = el('p', 'hpx-sub', 'نرافقك من أول علامة على النبات إلى خطة علاج دقيقة وفعّالة، مدعومة بالذكاء الاصطناعي وخبرة المهندسين الزراعيين.');
    txt.appendChild(sub);

    var btns = el('div', 'hpx-btns');
    var b1 = el('a', 'hpx-b1', 'ابدأ التشخيص الآن<svg viewBox="0 0 24 24"><path d="M19 12H5"/><path d="m11 6-6 6 6 6"/></svg>');
    b1.href = '/diagnose';
    var b2 = el('a', 'hpx-b2', '<svg viewBox="0 0 24 24"><path d="M8 5v14l11-7z"/></svg>اكتشف كيف يعمل');
    b2.href = '/services';
    btns.appendChild(b1); btns.appendChild(b2);
    txt.appendChild(btns);

    var proof = el('div', 'hpx-proof');
    proof.appendChild(el('span', 'hpx-pf', 'يثق بنا أكثر من <b>12,000+</b> مزارع'));
    proof.appendChild(el('span', 'hpx-stars', '★★★★★'));
    txt.appendChild(proof);

    wrap.appendChild(txt);

    var diag = el('div', 'hpx-diag');
    var dhead = el('div', 'hpx-dhead');
    dhead.appendChild(el('span', 'hpx-ok', '✓ تم التشخيص'));
    dhead.appendChild(el('span', 'hpx-dt', 'آفة: دودة ورق القطن'));
    diag.appendChild(dhead);
    var dimg = el('img', 'hpx-dimg');
    dimg.src = IMG.leaf;
    dimg.alt = 'ورقة قطن مصابة';
    diag.appendChild(dimg);
    diag.appendChild(el('div', 'hpx-bar', '<i></i>'));
    diag.appendChild(el('div', 'hpx-dl', '<span>دقة التشخيص</span><span>98%</span>'));
    var cta = el('a', 'hpx-cta', 'عرض خطة العلاج<svg viewBox="0 0 24 24"><path d="M19 12H5"/><path d="m11 6-6 6 6 6"/></svg>');
    cta.href = '/amrad';
    diag.appendChild(cta);
    wrap.appendChild(diag);

    var chipRow = el('div', 'hpx-chips', '');
    var chip = el('span', 'hpx-chip', '<svg viewBox="0 0 24 24"><path d="M4 8V4h4M20 8V4h-4M4 16v4h4M20 16v4h-4"/></svg>مسح جوي بدقة عالية');
    chipRow.appendChild(chip);
    wrap.appendChild(chipRow);

    var cards = el('div', 'hpx-cards');
    var data = [
      ['تشخيص فوري', 'حلّل صورة الورقة واعرف المشكلة في ثوانٍ.', ['M11 4a7 7 0 1 0 0 14 7 7 0 0 0 0-14Z', 'M20 20l-3.6-3.6']],
      ['علاج صحيح', 'توصيات دقيقة بالجرعة والتوقيت المناسب لمحصولك.', ['M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z', 'M14 3v5h5', 'M8.5 13h7', 'M8.5 17h4.5']],
      ['متابعة ذكية', 'تابع حالة محصولك خطوة بخطوة حتى الحصاد.', ['M4 18V9M10 18V5M16 18v-6M22 18H2']]
    ];
    for (var c = 0; c < data.length; c++) {
      var card = el('div', 'hpx-card');
      var ico = el('span', 'hpx-ico');
      var paths = '';
      for (var p = 0; p < data[c][2].length; p++) paths += '<path d="' + data[c][2][p] + '"/>';
      ico.innerHTML = '<svg viewBox="0 0 24 24">' + paths + '</svg>';
      if (c === 1) ico.style.setProperty('background', 'linear-gradient(180deg,#F98A2B,#EF6C00)', 'important');
      card.appendChild(ico);
      card.appendChild(el('h3', null, data[c][0]));
      card.appendChild(el('p', null, data[c][1]));
      cards.appendChild(card);
    }
    wrap.appendChild(cards);

    heroIn.appendChild(wrap);

    /* تمريرة أخيرة: ألوان الوردمارك زي الموك + دمج صورة الهيرو مع الصفحة */
    var paintEm = function () {
      var e2 = document.querySelector('.hpx-h2 .hpx-or');
      if (!e2) return;
      e2.style.setProperty('color', '#FF8A1F', 'important');
      e2.style.setProperty('-webkit-text-fill-color', '#FF8A1F', 'important');
      e2.style.setProperty('text-shadow', '0 3px 14px rgba(0,0,0,.6)', 'important');
      e2.style.setProperty('font-size', 'clamp(20px,5.6vw,34px)', 'important');
      e2.style.setProperty('font-weight', '900', 'important');
      e2.style.setProperty('line-height', '1.35', 'important');
    };
    paintEm();
    [0, 120, 350, 800, 1500, 2600].forEach(function (t) { setTimeout(paintEm, t); });
    var _pn = 0, _pi = setInterval(function () { paintEm(); if (++_pn > 30) clearInterval(_pi); }, 400);
    window.addEventListener('load', function () { paintEm(); setTimeout(paintEm, 300); setTimeout(paintEm, 1200); });
    var wmF = document.querySelector('.hpx-wm');
    if (wmF) {
      wmF.style.setProperty('filter', 'drop-shadow(0 6px 18px rgba(0,0,0,.6))', 'important');
      wmF.style.setProperty('mix-blend-mode', 'normal', 'important');
      wmF.style.setProperty('opacity', '1', 'important');
    }
    var bgF = document.querySelector('.hpx-bg');
    if (bgF) {
      var MX = 'linear-gradient(to bottom,transparent 0%,#000 14%,#000 52%,rgba(0,0,0,.35) 76%,transparent 100%),linear-gradient(to right,transparent 0%,#000 9%,#000 91%,transparent 100%)';
      bgF.style.setProperty('-webkit-mask-image', MX, 'important');
      bgF.style.setProperty('mask-image', MX, 'important');
      bgF.style.setProperty('-webkit-mask-composite', 'source-in', 'important');
      bgF.style.setProperty('mask-composite', 'intersect', 'important');
    }
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', build);
  else build();
  window.addEventListener('load', build);
})();


/* ---- home fix pass: no h-scroll, tight gaps, single tips row with full text ---- */
(function(){
  var css = "html,body{overflow-x:clip!important;max-width:100%!important}"
   + ".hero{padding-bottom:10px!important}"
   + ".home-tips .car-track{display:grid!important;grid-template-columns:1fr 1fr!important;gap:10px!important;height:auto!important;min-height:0!important;max-height:none!important;overflow:visible!important;background:transparent!important;border:0!important;box-shadow:none!important;-webkit-backdrop-filter:none!important;backdrop-filter:none!important}"
   + ".home-tips .cc{position:static!important;transform:none!important;left:auto!important;right:auto!important;width:auto!important;height:auto!important;min-height:0!important;max-height:none!important;opacity:1!important}"
   + ".home-tips .cc p,.home-tips .cc h3,.home-tips .cc h4,.home-tips .cc div{-webkit-line-clamp:unset!important;line-clamp:unset!important;overflow:visible!important;max-height:none!important}"
   + ".home-tips .car-nav,.home-tips .car-dots,.home-tips .cg-arrow{display:none!important}";
  function add(){ if(document.getElementById('hg-home-fix'))return; var s=document.createElement('style'); s.id='hg-home-fix'; s.textContent=css; document.head.appendChild(s); }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',add); else add();
  setTimeout(add,1200); setTimeout(add,3000);
})();


/* ---- tips: force one grid row set with full text (inline !important on the track) ---- */
(function(){
  function run(){
    var g=document.getElementById('home-tips-grid'); if(!g) return;
    g.style.setProperty('display','grid','important');
    g.style.setProperty('grid-template-columns','1fr','important');
    g.style.setProperty('gap','10px','important');
    g.style.setProperty('height','auto','important');
    g.style.setProperty('min-height','0','important');
    g.style.setProperty('max-height','none','important');
    g.style.setProperty('overflow','visible','important');
    g.style.setProperty('background','transparent','important');
    g.style.setProperty('border','0','important');
    g.style.setProperty('box-shadow','none','important');
    g.style.setProperty('-webkit-backdrop-filter','none','important');
    g.style.setProperty('backdrop-filter','none','important');
    var cs=g.children; for(var i=0;i<cs.length;i++){var c=cs[i];
      c.style.setProperty('position','static','important');
      c.style.setProperty('transform','none','important');
      c.style.setProperty('left','auto','important'); c.style.setProperty('right','auto','important');
      c.style.setProperty('width','auto','important'); c.style.setProperty('height','auto','important');
      c.style.setProperty('max-height','none','important'); c.style.setProperty('opacity','1','important');
      c.style.setProperty('display','flex','important');
      c.style.setProperty('align-items','flex-start','important');
      c.style.setProperty('gap','10px','important');
      var ic=c.firstElementChild;
      if(ic && ic.querySelector('svg,img') && ic.textContent.trim().length<3){
        ic.style.setProperty('flex','0 0 34px','important');
        ic.style.setProperty('width','34px','important');
        ic.style.setProperty('height','34px','important');
        ic.style.setProperty('min-height','0','important');
      }
      var tx=c.querySelectorAll('p,div,h3,h4,span');
      for(var j=0;j<tx.length;j++){ tx[j].style.setProperty('-webkit-line-clamp','unset','important');
        tx[j].style.setProperty('max-height','none','important'); tx[j].style.setProperty('overflow','visible','important'); }
    }
    var hide=document.querySelectorAll('.home-tips .car-nav,.home-tips .car-dots,.home-tips .cg-nav,.home-tips .cg-dots');
    for(var k=0;k<hide.length;k++) hide[k].style.setProperty('display','none','important');
  }
  [600,1600,3200,6000].forEach(function(t){ setTimeout(run,t); });
})();
