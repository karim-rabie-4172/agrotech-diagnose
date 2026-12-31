/* هيرو الرئيسية — نسخة الموك: النص على الصورة مباشرة، زجاج على البطاقات فقط */
(function () {
  'use strict';
  var CSS = [
    '.hpx-bg{position:absolute;inset:0;z-index:0;background:url(/images/brand/hero-drone-field.jpg?v=8) 64% 26%/cover no-repeat;filter:brightness(1.46) saturate(1.3) contrast(1.01)}',
    '.hpx-bg:after{content:"";position:absolute;inset:0;background:radial-gradient(120% 95% at 76% 4%,rgba(255,206,128,.42) 0%,rgba(255,196,110,.10) 42%,rgba(255,196,110,0) 62%),linear-gradient(90deg,rgba(6,32,20,.02) 0%,rgba(6,32,20,.10) 38%,rgba(4,26,16,.46) 100%)}',
    '.hpx-wrap{position:relative;z-index:1;max-width:1240px;margin:0 auto;display:grid;grid-template-columns:1fr;gap:16px;width:100%}',
    '.hpx-txt{text-align:right!important;background:none!important;border:0!important;box-shadow:none!important;padding:0!important;backdrop-filter:none!important;-webkit-backdrop-filter:none!important;display:flex!important;flex-direction:column;align-items:flex-start;min-width:0}',
    '.hpx-badge{display:inline-flex;align-items:center;gap:7px;padding:8px 14px;border-radius:999px;background:rgba(255,255,255,.10);border:1px solid rgba(255,255,255,.22);backdrop-filter:blur(12px) saturate(1.15);-webkit-backdrop-filter:blur(12px) saturate(1.15);color:#fff;font-size:12.5px;font-weight:800;box-shadow:0 8px 22px -14px rgba(0,0,0,.8),inset 0 1px 0 rgba(255,255,255,.5)}',
    '.hpx-badge svg{width:15px;height:15px;stroke:#7BD86A;fill:none;stroke-width:2}',
    '.hpx-wm{display:block;width:min(82vw,380px);height:auto;margin:10px 0 0 auto;filter:drop-shadow(0 8px 22px rgba(0,0,0,.55))}',
    '.hpx-line{width:min(60%,300px);height:3px;margin:4px 0 0 auto;border-radius:99px;background:linear-gradient(90deg,rgba(63,163,77,0) 0%,#3FA34D 45%,#8FE07C 100%)}',
    '.hpx-h2{margin:14px 0 0!important;text-align:right!important;color:#fff!important;-webkit-text-fill-color:#fff!important;font-size:clamp(23px,6.2vw,40px)!important;font-weight:900!important;line-height:1.28!important;text-shadow:0 4px 18px rgba(0,0,0,.65)}',
    '.hpx-h2 em{display:block!important;font-style:normal!important;color:#FF8A1F!important;-webkit-text-fill-color:#FF8A1F!important;font-size:1em!important;line-height:1.28!important;margin-top:2px!important;text-shadow:0 4px 16px rgba(0,0,0,.7)}',
    '.hero .hpx-wrap .hpx-h2 em .hpx-or{color:#FF8A1F!important;-webkit-text-fill-color:#FF8A1F!important;text-shadow:0 4px 16px rgba(0,0,0,.7)!important;display:inline-block!important;font-size:1em!important;font-weight:900!important;line-height:1.28!important}',
    '.hpx-sub{margin:12px 0 0;text-align:right;color:#fff;font-size:14.5px;line-height:1.9;font-weight:600;max-width:540px;text-shadow:0 2px 14px rgba(0,0,0,.85)}',
    '.hpx-btns{display:flex;gap:10px;margin:16px 0 0;flex-wrap:wrap;justify-content:flex-start;width:100%}',
    '.hpx-btns a{flex:1 1 46%;min-width:150px;height:54px;border-radius:15px;display:inline-flex;align-items:center;justify-content:center;gap:8px;font-size:14.5px;font-weight:900;text-decoration:none}',
    '.hpx-b1{background:linear-gradient(180deg,#F98A2B,#EF6C00);color:#fff;box-shadow:0 14px 26px -16px rgba(239,108,0,.95)}',
    '.hpx-b2{background:rgba(255,255,255,.18);border:1px solid rgba(255,255,255,.48);color:#fff;backdrop-filter:blur(12px) saturate(1.15);-webkit-backdrop-filter:blur(12px) saturate(1.15);box-shadow:inset 0 1px 0 rgba(255,255,255,.5)}',
    '.hpx-btns svg{width:17px;height:17px;stroke:currentColor;fill:none;stroke-width:2.2}',
    '.hpx-proof{display:flex;align-items:center;gap:9px;margin:16px 0 0;justify-content:flex-start;flex-wrap:wrap;width:100%}',
    '.hpx-av{display:flex;flex-direction:row-reverse}',
    '.hpx-av img{width:30px;height:30px;border-radius:50%;object-fit:cover;border:2px solid rgba(255,255,255,.8);margin-right:-9px}',
    '.hpx-av img:first-child{margin-right:0}',
    '.hpx-pf{color:#fff;font-size:13px;font-weight:800;text-shadow:0 2px 10px rgba(0,0,0,.8)}',
    '.hpx-pf b{color:#F5720B;font-size:15px}',
    '.hpx-stars{color:#FFB020;font-size:13px;letter-spacing:2px;text-shadow:0 2px 8px rgba(0,0,0,.7)}',
    '.hpx-diag{order:2;background:rgba(255,255,255,.10);border:1px solid rgba(255,255,255,.22);border-radius:16px;padding:10px;backdrop-filter:blur(14px) saturate(1.2);-webkit-backdrop-filter:blur(14px) saturate(1.2);box-shadow:0 20px 44px -28px rgba(0,0,0,.65),inset 0 1px 0 rgba(255,255,255,.9);max-width:330px;width:100%}',
    '.hpx-dhead{display:flex;align-items:center;justify-content:space-between;gap:8px}',
    '.hpx-ok{display:inline-flex;align-items:center;gap:5px;background:linear-gradient(180deg,#4CAF50,#2E9E3F);color:#fff;font-size:10.5px;font-weight:900;padding:5px 10px;border-radius:999px;box-shadow:0 6px 14px -10px rgba(0,0,0,.8)}',
    '.hpx-dt{color:#fff;font-size:12.5px;font-weight:900;background:transparent;padding:0}',
    '.hpx-dimg{display:block;width:100%;height:112px;object-fit:cover;border-radius:12px;margin:8px 0 0}',
    '.hpx-bar{height:7px;border-radius:99px;background:rgba(255,255,255,.24);margin:8px 0 0;overflow:hidden}',
    '.hpx-bar i{display:block;height:100%;width:98%;background:linear-gradient(90deg,#7BD86A,#3FA34D)}',
    '.hpx-dl{display:flex;justify-content:space-between;color:rgba(255,255,255,.92);font-size:10.5px;font-weight:800;margin:5px 0 0}',,'.hpx-dl span:last-child{color:#9CE87A!important;font-weight:900!important}',
    '.hpx-cta{display:flex;align-items:center;justify-content:center;gap:7px;height:40px;border-radius:11px;margin:9px 0 0;background:linear-gradient(180deg,#4CAF50,#2E7D32);color:#fff;font-size:12.5px;font-weight:900;text-decoration:none;box-shadow:0 12px 22px -14px rgba(46,125,50,.95)}',
    '.hpx-cta svg{width:15px;height:15px;stroke:#fff;fill:none;stroke-width:2.4}',
    '.hpx-chips{order:3;display:flex;justify-content:center}',
    '.hpx-chip{display:inline-flex;align-items:center;gap:6px;padding:9px 13px;border-radius:999px;background:rgba(255,255,255,.18);border:1px solid rgba(255,255,255,.46);backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px);color:#fff;font-size:11.5px;font-weight:800;box-shadow:inset 0 1px 0 rgba(255,255,255,.45)}',
    '.hpx-chip svg{width:14px;height:14px;stroke:#7BD86A;fill:none;stroke-width:2}',
    '.hpx-cards{order:4;display:grid;grid-template-columns:1fr;gap:10px}',
    '.hpx-card{background:rgba(255,255,255,.10);border:1px solid rgba(255,255,255,.22);border-radius:14px;padding:12px;backdrop-filter:blur(14px) saturate(1.2);-webkit-backdrop-filter:blur(14px) saturate(1.2);box-shadow:0 16px 34px -26px rgba(0,0,0,.6),inset 0 1px 0 rgba(255,255,255,.9);text-align:right}',
    '.hpx-ico{width:40px;height:40px;border-radius:50%;display:inline-flex;align-items:center;justify-content:center;background:linear-gradient(180deg,#4CAF50,#2E7D32);box-shadow:0 8px 18px -12px rgba(0,0,0,.9)}',
    '.hpx-ico svg{width:20px;height:20px;stroke:#fff;fill:none;stroke-width:2.2}',
    '.hpx-card h3{margin:8px 0 0;color:#fff;font-size:14.5px;font-weight:900;text-shadow:none}',
    '.hpx-card p{margin:4px 0 0;color:rgba(255,255,255,.92);font-size:11.5px;line-height:1.7;font-weight:600;text-shadow:none}',
    '@media(min-width:900px){',
    '.hpx-wrap{grid-template-columns:600px 1fr;grid-template-areas:"text diag" "text cards";gap:18px 30px;align-items:start}',
    '.hpx-txt{grid-area:text;width:100%;justify-self:stretch;align-items:flex-start}',
    '.hpx-diag{grid-area:diag;max-width:272px;margin-top:4px}',
    '.hpx-cards{grid-area:cards;grid-template-columns:repeat(3,1fr);margin-top:0;align-self:end}',
    '.hpx-chips{order:0;position:absolute;left:34%;top:53%;z-index:3;justify-content:flex-start}',
    '.hpx-wm{width:min(45vw,560px);margin-right:0}',
    '.hpx-line{width:min(58%,330px)}',
    '.hpx-h2{font-size:clamp(26px,2.7vw,42px)!important}',
    '.hpx-btns a{flex:0 1 auto;min-width:190px}',
    '.hpx-dimg{height:128px}',
    '}'
  ].join('');

  var IMG = {
    wm: '/images/brand/gharsa-wordmark-mock.png',
    leaf: '/images/heroes/cotton-opt.jpg',
    av: ['/images/brand/kareem-avatar.png', '/images/brand/kareem-face-2026.png', '/images/brand/kareem-portrait-2026.webp', '/images/brand/kareem-badge.jpg', '/images/brand/kareem-advice-2026.jpg']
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

    var hero = document.querySelector('.hero');
    if (hero && !document.querySelector('.hpx-bg')) {
      var bg = el('div', 'hpx-bg');
      hero.style.setProperty('position', 'relative', 'important');
      hero.appendChild(bg);
    }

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
    wm.src = IMG.wm + '?v=5';
    wm.alt = 'غرسة';
    wm.style.setProperty('filter', 'drop-shadow(0 8px 22px rgba(0,0,0,.55))', 'important');
    txt.appendChild(wm);

    txt.appendChild(el('div', 'hpx-line'));

    var h2 = el('h2', 'hpx-h2', 'من الغَرض…<em><span class="hpx-or">إلى العلاج الصحيح</span></em>');
    txt.appendChild(h2);

    txt.appendChild(el('p', 'hpx-sub', 'نرافقك من أول علامة على النبات إلى خطة علاج دقيقة وفعّالة، مدعومة بالذكاء الاصطناعي وخبرة المهندسين الزراعيين.'));

    var btns = el('div', 'hpx-btns');
    var b1 = el('a', 'hpx-b1', 'ابدأ التشخيص الآن<svg viewBox="0 0 24 24"><path d="M19 12H5"/><path d="m11 6-6 6 6 6"/></svg>');
    b1.href = '/diagnose';
    var b2 = el('a', 'hpx-b2', '<svg viewBox="0 0 24 24"><path d="M8 5v14l11-7z"/></svg>اكتشف كيف يعمل');
    b2.href = '/services';
    btns.appendChild(b1); btns.appendChild(b2);
    txt.appendChild(btns);

    var proof = el('div', 'hpx-proof');
    var av = el('div', 'hpx-av');
    for (var a = 0; a < IMG.av.length; a++) { var im = el('img'); im.src = IMG.av[a]; im.alt = ''; av.appendChild(im); }
    proof.appendChild(av);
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

    var chipRow = el('div', 'hpx-chips');
    chipRow.appendChild(el('span', 'hpx-chip', '<svg viewBox="0 0 24 24"><path d="M4 8V4h4M20 8V4h-4M4 16v4h4M20 16v4h-4"/></svg>مسح جوي بدقة عالية'));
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
      for (var p2 = 0; p2 < data[c][2].length; p2++) paths += '<path d="' + data[c][2][p2] + '"/>';
      ico.innerHTML = '<svg viewBox="0 0 24 24">' + paths + '</svg>';
      if (c === 1) ico.style.setProperty('background', 'linear-gradient(180deg,#F98A2B,#EF6C00)', 'important');
      card.appendChild(ico);
      card.appendChild(el('h3', null, data[c][0]));
      card.appendChild(el('p', null, data[c][1]));
      cards.appendChild(card);
    }
    wrap.appendChild(cards);

    heroIn.appendChild(wrap);

    var paintEm = function () {
      var e2 = document.querySelector('.hpx-h2 .hpx-or');
      if (!e2) return;
      e2.style.setProperty('color', '#FF8A1F', 'important');
      e2.style.setProperty('-webkit-text-fill-color', '#FF8A1F', 'important');
      e2.style.setProperty('text-shadow', '0 4px 16px rgba(0,0,0,.7)', 'important');
      e2.style.setProperty('font-weight', '900', 'important');
    };
    paintEm();
    [0, 150, 400, 900, 1600, 2600].forEach(function (t) { setTimeout(paintEm, t); });
    var _pn = 0, _pi = setInterval(function () { paintEm(); if (++_pn > 24) clearInterval(_pi); }, 400);
    window.addEventListener('load', function () { paintEm(); setTimeout(paintEm, 300); setTimeout(paintEm, 1200); });

    /* الزجاج الفاتح: نضبطه inline عشان تمريرة الزجاج العامة في site-extras متغلبوش */
    var paintLight = function () {
      var dg = document.querySelector('.hpx-diag');
      if (dg) {
        dg.style.setProperty('background', 'rgba(255,255,255,.10)', 'important');
        dg.style.setProperty('border', '1px solid rgba(255,255,255,.22)', 'important');
        dg.style.setProperty('box-shadow', '0 20px 44px -28px rgba(0,0,0,.55)', 'important');
        dg.style.setProperty('backdrop-filter', 'blur(16px) saturate(1.15)', 'important');
        dg.style.setProperty('-webkit-backdrop-filter', 'blur(16px) saturate(1.15)', 'important');
      }
      var dt = document.querySelector('.hpx-dt');
      if (dt) {
        dt.style.setProperty('color', '#ffffff', 'important');
        dt.style.setProperty('-webkit-text-fill-color', '#ffffff', 'important');
        dt.style.setProperty('background', 'transparent', 'important');
        dt.style.setProperty('text-shadow', '0 2px 8px rgba(0,0,0,.55)', 'important');
      }
      var dl = document.querySelectorAll('.hpx-dl span');
      if (dl.length > 1) {
        dl[0].style.setProperty('color', 'rgba(255,255,255,.92)', 'important');
        dl[0].style.setProperty('-webkit-text-fill-color', 'rgba(255,255,255,.92)', 'important');
        dl[0].style.setProperty('text-shadow', '0 2px 8px rgba(0,0,0,.55)', 'important');
        dl[1].style.setProperty('color', '#9CE87A', 'important');
        dl[1].style.setProperty('-webkit-text-fill-color', '#9CE87A', 'important');
        dl[1].style.setProperty('text-shadow', '0 2px 8px rgba(0,0,0,.55)', 'important');
      }
      var ok = document.querySelector('.hpx-ok');
      if (ok) {
        ok.style.setProperty('background', 'linear-gradient(180deg,#4CAF50,#2E9E3F)', 'important');
        ok.style.setProperty('color', '#fff', 'important');
        ok.style.setProperty('-webkit-text-fill-color', '#fff', 'important');
        ok.style.setProperty('text-shadow', '0 2px 8px rgba(0,0,0,.55)', 'important');
      }
      var cta2 = document.querySelector('.hpx-cta');
      if (cta2) {
        cta2.style.setProperty('background', 'linear-gradient(180deg,#4CAF50,#2E7D32)', 'important');
        cta2.style.setProperty('color', '#fff', 'important');
        cta2.style.setProperty('-webkit-text-fill-color', '#fff', 'important');
      }
      var icos = document.querySelectorAll('.hpx-ico');
      for (var k = 0; k < icos.length; k++) {
        icos[k].style.setProperty('background', k === 1 ? 'linear-gradient(180deg,#F98A2B,#EF6C00)' : 'linear-gradient(180deg,#4CAF50,#2E7D32)', 'important');
        icos[k].style.setProperty('box-shadow', '0 8px 18px -12px rgba(0,0,0,.7)', 'important');
        var sv = icos[k].querySelector('svg');
        if (sv) { sv.style.setProperty('stroke', '#fff', 'important'); sv.style.setProperty('fill', 'none', 'important'); }
      }
      var bi = document.querySelector('.hpx-bar i');
      if (bi) bi.style.setProperty('background', 'linear-gradient(90deg,#7BD86A,#3FA34D)', 'important');
      var cards = document.querySelectorAll('.hpx-card');
      for (var i = 0; i < cards.length; i++) {
        var c = cards[i];
        c.style.setProperty('background', 'rgba(255,255,255,.10)', 'important');
        c.style.setProperty('border', '1px solid rgba(255,255,255,.22)', 'important');
        c.style.setProperty('box-shadow', '0 16px 34px -26px rgba(0,0,0,.5)', 'important');
        c.style.setProperty('backdrop-filter', 'blur(16px) saturate(1.15)', 'important');
        c.style.setProperty('-webkit-backdrop-filter', 'blur(16px) saturate(1.15)', 'important');
        var h3 = c.querySelector('h3');
        if (h3) {
          h3.style.setProperty('color', '#ffffff', 'important');
          h3.style.setProperty('-webkit-text-fill-color', '#ffffff', 'important');
          h3.style.setProperty('text-shadow', '0 2px 8px rgba(0,0,0,.55)', 'important');
        }
        var pp = c.querySelector('p');
        if (pp) {
          pp.style.setProperty('color', 'rgba(255,255,255,.92)', 'important');
          pp.style.setProperty('-webkit-text-fill-color', 'rgba(255,255,255,.92)', 'important');
          pp.style.setProperty('text-shadow', '0 2px 8px rgba(0,0,0,.55)', 'important');
        }
      }
      var chp = document.querySelector('.hpx-chip');
      if (chp) {
        chp.style.setProperty('background', 'rgba(255,255,255,.10)', 'important');
        chp.style.setProperty('border', '1px solid rgba(255,255,255,.22)', 'important');
        chp.style.setProperty('color', '#fff', 'important');
        chp.style.setProperty('-webkit-text-fill-color', '#fff', 'important');
        chp.style.setProperty('backdrop-filter', 'blur(12px) saturate(1.15)', 'important');
        chp.style.setProperty('-webkit-backdrop-filter', 'blur(12px) saturate(1.15)', 'important');
      }
      var bdg = document.querySelector('.hpx-badge');
      if (bdg) {
        bdg.style.setProperty('background', 'rgba(255,255,255,.10)', 'important');
        bdg.style.setProperty('border', '1px solid rgba(255,255,255,.22)', 'important');
        bdg.style.setProperty('backdrop-filter', 'blur(12px) saturate(1.15)', 'important');
        bdg.style.setProperty('-webkit-backdrop-filter', 'blur(12px) saturate(1.15)', 'important');
      }
    };

    paintLight();
    [0, 150, 400, 900, 1600, 2500, 4000, 6000, 9000, 13000, 18000].forEach(function (t) { setTimeout(paintLight, t); });
    var _lp = 0, _li = setInterval(function () { paintLight(); if (++_lp > 60) clearInterval(_li); }, 350);
    window.addEventListener('load', function () { paintLight(); setTimeout(paintLight, 400); setTimeout(paintLight, 1500); });
    try {
      var busy = false;
      var mo = new MutationObserver(function () { if (busy) return; busy = true; paintLight(); setTimeout(function () { busy = false; }, 60); });
      var obs = document.querySelectorAll('.hpx-diag, .hpx-card');
      for (var oi = 0; oi < obs.length; oi++) mo.observe(obs[oi], { attributes: true, attributeFilter: ['style'] });
    } catch (e) {}

    var wmF = document.querySelector('.hpx-wm');
    if (wmF) {
      wmF.style.setProperty('filter', 'drop-shadow(0 8px 22px rgba(0,0,0,.55))', 'important');
      wmF.style.setProperty('mix-blend-mode', 'normal', 'important');
      wmF.style.setProperty('opacity', '1', 'important');
    }
    var bgF = document.querySelector('.hpx-bg');
    if (bgF) {
      var MX = 'linear-gradient(to bottom,transparent 0%,#000 12%,#000 56%,rgba(0,0,0,.35) 80%,transparent 100%),linear-gradient(to right,transparent 0%,#000 8%,#000 92%,transparent 100%)';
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

/* ---- tips: static single-column cards, full text, no carousel ---- */
(function(){
  function run(){
    var g=document.getElementById('home-tips-grid');
    if(!g || document.getElementById('hg-tips-static')) return;
    var cards=[].slice.call(g.querySelectorAll('.cc'));
    if(cards.length<2) return;
    var box=document.createElement('div');
    box.id='hg-tips-static';
    box.style.cssText='display:grid;grid-template-columns:1fr;gap:10px;margin:14px auto 0;max-width:720px;width:100%';
    cards.forEach(function(c){
      var d=document.createElement('div');
      d.style.cssText='background:linear-gradient(rgba(255,255,255,.16),rgba(255,255,255,.06));border:1px solid rgba(255,255,255,.3);border-radius:14px;padding:14px;color:#fff;-webkit-backdrop-filter:blur(11px) saturate(1.2);backdrop-filter:blur(11px) saturate(1.2);box-shadow:0 10px 24px -20px rgba(0,0,0,.7)';
      d.innerHTML=c.innerHTML;
      var els=d.querySelectorAll('*');
      for(var i=0;i<els.length;i++){
        var e=els[i];
        e.style.removeProperty('opacity');
        e.style.removeProperty('transform');
        e.style.removeProperty('visibility');
        e.style.removeProperty('position');
        e.style.setProperty('-webkit-line-clamp','unset');
        e.style.setProperty('max-height','none');
        e.style.setProperty('overflow','visible');
        e.style.setProperty('color','#fff');
        e.style.setProperty('-webkit-text-fill-color','#fff');
      }
      box.appendChild(d);
    });
    g.parentNode.insertBefore(box,g);
    g.style.setProperty('display','none','important');
    var host=g.closest('.car-host')||g.parentNode;
    var junk=host.querySelectorAll('.car-nav,.car-dots,.cg-nav,.cg-dots,.car-arrow,.car-btn');
    for(var k=0;k<junk.length;k++) junk[k].style.setProperty('display','none','important');
  }
  [800,2000,4000,7000].forEach(function(t){ setTimeout(run,t); });
})();
