/* غرسة | الهيرو الداخلي — يفرض الزجاج والقيم inline عشان تمريرة site-extras متغلبوش */
(function () {
  var TINT = 'rgba(255,255,255,.14)', LINE = 'rgba(255,255,255,.30)', BLUR = 'blur(14px) saturate(1.1)';
  var GLASS = '.ih-badge,.ih-btn-glass,.ih-card,.ih-chip,.ih-feat';
  var SH = '0 1px 3px rgba(0,0,0,.7),0 3px 12px rgba(0,0,0,.55)';
  var TXT = '.ih-h1,.ih-h1 span,.ih-p,.ih-sub,.ih-note,.ih-badge,.ih-trust b,.ih-btn-glass,.ih-chip,.ih-feat h3,.ih-feat p,.ih-diag-top,.ih-diag-name,.ih-meter-row,.ih-meta';
  var WHITE = '.ih-h1,.ih-h1 span,.ih-p,.ih-badge,.ih-trust b,.ih-btn-glass';
  var SOFT = '.ih-note';
  var DARK = '.ih-diag-top,.ih-diag-name,.ih-meter-row,.ih-meta,.ih-up-top,.ih-up-txt b,.ih-feat h3,.ih-quote p,.ih-step,.ih-quote .who';
  var DARKSOFT = '.ih-up-txt span,.ih-feat p';
  function setv(e, p, v) {
    try { if (e.style.getPropertyValue(p) !== v) e.style.setProperty(p, v, 'important'); } catch (x) {}
  }
  function each(sel, fn) {
    var n = document.querySelectorAll(sel);
    for (var i = 0; i < n.length; i++) fn(n[i]);
  }
  function paint() {
    each(GLASS, function (e) {
      setv(e, 'background', TINT);
      setv(e, 'background-image', 'none');
      setv(e, 'border', '1px solid ' + LINE);
      setv(e, 'backdrop-filter', BLUR);
      setv(e, '-webkit-backdrop-filter', BLUR);
      setv(e, 'box-shadow', 'none');
      setv(e, 'text-shadow', SH);
    });
    each(WHITE, function (e) {
      setv(e, 'color', '#fff');
      setv(e, '-webkit-text-fill-color', '#fff');
      setv(e, 'background-image', 'none');
    });
    each(SOFT, function (e) {
      setv(e, 'color', 'rgba(255,255,255,.9)');
      setv(e, '-webkit-text-fill-color', 'rgba(255,255,255,.9)');
    });
    each(DARK, function (e) { setv(e, 'color', '#fff'); setv(e, '-webkit-text-fill-color', '#fff'); });
    each(TXT, function (e) { setv(e, 'text-shadow', SH); });
    each(DARKSOFT, function (e) { setv(e, 'color', 'rgba(255,255,255,.88)'); setv(e, '-webkit-text-fill-color', 'rgba(255,255,255,.88)'); });
    each('.ih-diag-name b,.ih-h1 .ih-leaf,.ih-dot,.ih-h1 .or,.ih-sub', function (e) {
      setv(e, 'color', '#FF8A1F');
      setv(e, '-webkit-text-fill-color', '#FF8A1F');
    });
    var b = document.querySelector('.ih-btn-primary');
    if (b) { setv(b, 'background', '#FF8A1F'); setv(b, 'color', '#fff'); }
    var c = document.querySelector('.ih-diag-cta');
    if (c) { setv(c, 'background', '#1E7D3E'); setv(c, 'color', '#fff'); }
    var bg = document.querySelector('.ih-bg');
    if (bg) {
      setv(bg, 'background', 'none'); setv(bg, 'border', '0');
      var st = document.getElementById('ih-v22-style');
      if (!st) {
        st = document.createElement('style'); st.id = 'ih-v22-style';
        st.textContent = '.ih-bg:after{background:none!important;background-image:none!important;opacity:0!important}';
        document.head.appendChild(st);
      }
    }
  }
  var queued = false;
  function schedule() {
    if (queued) return;
    queued = true;
    setTimeout(function () { queued = false; paint(); }, 60);
  }
  paint();
  [150, 500, 1200, 2400, 4000].forEach(function (t) { setTimeout(paint, t); });
  var __n = 0, __iv = setInterval(function () { paint(); if (++__n > 700) clearInterval(__iv); }, 200);
  window.addEventListener('scroll', schedule, { passive: true });
  window.addEventListener('load', function () { paint(); setTimeout(paint, 700); });
  try {
    var mo = new MutationObserver(schedule);
    mo.observe(document.documentElement, { attributes: true, subtree: true, attributeFilter: ['style'] });
    setTimeout(function () { mo.disconnect(); }, 120000);
  } catch (e) {}
})();

/* v36 — تعتيم صورة الهيرو قليلاً */
(function () {
  var TINT = 'rgba(255,255,255,.14)', LINE = 'rgba(255,255,255,.30)', BLUR = 'blur(14px) saturate(1.1)';
  var SH = '0 1px 3px rgba(0,0,0,.7),0 3px 12px rgba(0,0,0,.55)';
  function setv(e, p, v) { try { if (e.style.getPropertyValue(p) !== v) e.style.setProperty(p, v, 'important'); } catch (x) {} }
  function each(sel, fn) { var n = document.querySelectorAll(sel); for (var i = 0; i < n.length; i++) fn(n[i]); }
  function veil() {
    if (document.getElementById('ih-v35-style')) return;
    var st = document.createElement('style'); st.id = 'ih-v35-style';
    st.textContent = '.ih-bg:after{content:""!important;position:absolute!important;inset:0!important;background:linear-gradient(270deg,rgba(0,0,0,.50) 0%,rgba(0,0,0,.16) 46%,rgba(0,0,0,.30) 100%)!important;opacity:1!important;pointer-events:none!important}@media(max-width:860px){.ih-bg:after{background:rgba(0,0,0,.30)!important}}';
    document.head.appendChild(st);
  }
  function go() {
    veil();
    each('.ih-bg img', function (e) {
      setv(e, 'filter', 'brightness(.74) saturate(1.06) contrast(1.03)');
    });
    each('.ih-badge,.ih-btn-glass,.ih-card,.ih-chip,.ih-feat,.ih [data-fx-glass]', function (e) {
      setv(e, 'background', TINT); setv(e, 'background-image', 'none');
      setv(e, 'border', '1px solid ' + LINE);
      setv(e, 'backdrop-filter', BLUR); setv(e, '-webkit-backdrop-filter', BLUR);
      setv(e, 'box-shadow', '0 8px 24px rgba(0,0,0,.18)');
      setv(e, 'text-shadow', SH);
    });
    each('.ih-h1,.ih-h1 span,.ih-p,.ih-sub,.ih-note,.ih-trust b,.ih-diag-top,.ih-meter-row,.ih-meta,.ih-feat h3,.ih-feat p', function (e) {
      setv(e, 'text-shadow', SH);
    });
    each('.qd-bar', function (e) {
      setv(e, 'background', 'transparent'); setv(e, 'background-image', 'none');
      setv(e, 'border', '0'); setv(e, 'box-shadow', 'none');
      setv(e, 'backdrop-filter', 'none'); setv(e, '-webkit-backdrop-filter', 'none');
    });
    each('.qd-bar [data-fx-glass]', function (e) {
      setv(e, 'background', TINT); setv(e, 'background-image', 'none');
      setv(e, 'border', '1px solid ' + LINE);
      setv(e, 'backdrop-filter', BLUR); setv(e, '-webkit-backdrop-filter', BLUR);
      setv(e, 'box-shadow', 'none');
    });
    each('.sv-sec', function (e) {
      setv(e, 'background', '#0B2118'); setv(e, 'background-image', 'none');
      setv(e, 'border', '0'); setv(e, 'box-shadow', 'none');
      setv(e, 'backdrop-filter', 'none'); setv(e, '-webkit-backdrop-filter', 'none');
    });
    each('.sv-c', function (e) {
      setv(e, 'background', TINT); setv(e, 'background-image', 'none');
      setv(e, 'border', '1px solid ' + LINE);
      setv(e, 'backdrop-filter', BLUR); setv(e, '-webkit-backdrop-filter', BLUR);
      setv(e, 'box-shadow', 'none');
    });
  }
  var tk = null;
  function soon() { if (tk) return; tk = setTimeout(function () { tk = null; go(); }, 140); }
  go();
  [150, 500, 1200, 2400, 4000].forEach(function (t) { setTimeout(go, t); });
  var n = 0, iv = setInterval(function () { go(); if (++n > 200) clearInterval(iv); }, 400);
  window.addEventListener('scroll', soon, { passive: true });
  window.addEventListener('load', function () { go(); setTimeout(go, 700); });
  try {
    var mo = new MutationObserver(soon);
    mo.observe(document.documentElement, { attributes: true, subtree: true, attributeFilter: ['style'] });
    setTimeout(function () { mo.disconnect(); }, 90000);
  } catch (e) {}
})();

/* v37 — وضع الزجاج الكامل للصفحة (يشتغل فقط لو فيه #pg-glass) */
(function () {
  if (!document.getElementById('pg-glass')) return;
  var TINT = 'rgba(255,255,255,.08)', LINE = 'rgba(255,255,255,.26)', BLUR = 'blur(14px) saturate(1.1)';
  function setv(e, p, v) { try { if (e.style.getPropertyValue(p) !== v) e.style.setProperty(p, v, 'important'); } catch (x) {} }
  function each(sel, fn) { var n = document.querySelectorAll(sel); for (var i = 0; i < n.length; i++) fn(n[i]); }
  function go() {
    var himg = document.querySelector('.ih-bg img');
    var isrc = himg ? himg.getAttribute('src') : '';
    each('main,main.pg,main.sv-page,body', function (e) {
      setv(e, 'background-color', 'transparent');
      setv(e, 'background-image', 'none');
    });
    var H = document.documentElement;
    setv(H, 'background-color', '#08170F');
    if (isrc) {
      setv(H, 'background-image', 'linear-gradient(rgba(6,22,15,.78),rgba(6,22,15,.78)),url("' + isrc + '")');
      setv(H, 'background-size', 'cover');
      setv(H, 'background-position', 'center center');
      setv(H, 'background-attachment', 'fixed');
      setv(H, 'background-repeat', 'no-repeat');
    }
    each('.fx-ps,#gx-bg,.fx-bg', function (e) {
      setv(e, 'background', 'none'); setv(e, 'background-image', 'none');
    });
    each('main section,main .sv-sec,main .sv-cta,main>div', function (e) {
      setv(e, 'background', 'transparent'); setv(e, 'background-image', 'none');
      setv(e, 'backdrop-filter', 'none'); setv(e, '-webkit-backdrop-filter', 'none');
      setv(e, 'box-shadow', 'none');
    });
    each('main .sv-c,main [class*="-card"],main form,main table,main .box', function (e) {
      setv(e, 'background', TINT); setv(e, 'background-image', 'none');
      setv(e, 'border', '1px solid ' + LINE);
      setv(e, 'backdrop-filter', BLUR); setv(e, '-webkit-backdrop-filter', BLUR);
      setv(e, 'box-shadow', '0 10px 30px rgba(0,0,0,.18)');
    });
    each('main input,main textarea,main select', function (e) {
      setv(e, 'background', 'rgba(255,255,255,.06)');
      setv(e, 'background-image', 'none');
      setv(e, 'border', '1px solid ' + LINE);
      setv(e, 'color', '#fff');
    });
  }
  var tk = null;
  function soon() { if (tk) return; tk = setTimeout(function () { tk = null; go(); }, 150); }
  go();
  [200, 700, 1600, 3000].forEach(function (t) { setTimeout(go, t); });
  var n = 0, iv = setInterval(function () { go(); if (++n > 120) clearInterval(iv); }, 500);
  window.addEventListener('scroll', soon, { passive: true });
  try { var mo = new MutationObserver(soon); mo.observe(document.documentElement, { attributes: true, subtree: true, attributeFilter: ['style'] }); setTimeout(function(){mo.disconnect();},60000);} catch(e){}
})();

/* v39 — per-section distinct shapes, icons and motion */
(function () {
  var CSS = [
    '.sx-sec{position:relative}',
    '.sx-dec{position:absolute;inset:0;pointer-events:none;z-index:0;opacity:.55;overflow:hidden;border-radius:18px}',
    '.sx-dec:before,.sx-dec:after{content:"";position:absolute;display:block}',
    '.sx-a .sx-dec:before{width:150px;height:150px;top:-28px;left:-18px;border-radius:60% 40% 55% 45%/50% 60% 40% 50%;background:radial-gradient(60% 40% at 30% 60%,rgba(255,138,31,.35),transparent 70%),radial-gradient(50% 60% at 70% 30%,rgba(60,200,120,.30),transparent 70%);filter:blur(2px)}',
    '.sx-a .sx-dec:after{width:92px;height:92px;bottom:8%;right:4%;border-radius:50% 0 50% 50%;transform:rotate(20deg);background:linear-gradient(135deg,rgba(255,138,31,.22),transparent 70%)}',
    '.sx-b .sx-dec:before{content:"\\201D";font-size:170px;line-height:.8;top:-24px;right:2%;color:rgba(255,255,255,.10);font-family:Georgia,serif}',
    '.sx-b .sx-dec:after{width:2px;height:70%;top:15%;left:0;background:linear-gradient(180deg,rgba(255,138,31,.5),transparent)}',
    '.sx-c .sx-dec:before{width:170px;height:120px;top:10%;left:2%;background-image:radial-gradient(rgba(255,255,255,.30) 1.6px,transparent 1.6px);background-size:18px 18px;-webkit-mask-image:radial-gradient(circle at 30% 40%,#000 30%,transparent 75%);mask-image:radial-gradient(circle at 30% 40%,#000 30%,transparent 75%)}',
    '.sx-c .sx-dec:after{width:220px;height:220px;bottom:-70px;right:-40px;border-radius:50%;background:radial-gradient(circle,rgba(255,138,31,.22),transparent 65%)}',
    '.sx-d .sx-dec:before{width:180px;height:180px;top:-46px;left:5%;border-radius:50%;border:1px solid rgba(255,255,255,.18);box-shadow:0 0 0 22px rgba(255,255,255,.05),0 0 0 44px rgba(255,255,255,.03)}',
    '.sx-d .sx-dec:after{width:70px;height:70px;bottom:10%;right:6%;border-radius:50%;border:1px dashed rgba(255,138,31,.45)}',
    '.sx-e .sx-dec:before{width:240px;height:240px;top:-70px;right:-50px;transform:rotate(8deg);background:repeating-linear-gradient(135deg,rgba(255,255,255,.12) 0 2px,transparent 2px 14px);-webkit-mask-image:radial-gradient(circle at 60% 40%,#000 35%,transparent 72%);mask-image:radial-gradient(circle at 60% 40%,#000 35%,transparent 72%)}',
    '.sx-e .sx-dec:after{width:130px;height:130px;bottom:-34px;left:3%;border-radius:30% 70% 60% 40%;background:linear-gradient(135deg,rgba(60,200,120,.25),transparent 70%)}',
    '.car-track>*:not(.car-on){visibility:hidden!important}',
    '.car-host{overflow:hidden!important}',
    'main .sv-c{overflow:visible!important;height:auto!important;min-height:0!important}',
    '.car-pager{display:flex!important;gap:8px!important;justify-content:center!important;align-items:center!important;min-height:36px!important;margin:10px 0 6px!important;height:auto!important}',
    '.car-pager button{min-width:28px!important;width:auto!important;height:28px!important;line-height:26px!important;border-radius:9px!important;background:rgba(255,255,255,.12)!important;border:1px solid rgba(255,255,255,.30)!important;color:#fff!important;font-size:12.5px!important;padding:0 8px!important}',
    '.car-pager button.on{background:#FF8A1F!important;border-color:#FF8A1F!important}',
    '.car-more{min-height:34px!important;height:auto!important;padding:6px 18px!important;border-radius:999px!important;background:rgba(255,255,255,.12)!important;border:1px solid rgba(255,255,255,.30)!important;color:#fff!important;line-height:1.5!important;font-size:13px!important}',
    '.car-arrow{min-width:30px!important;width:30px!important;height:30px!important;border-radius:50%!important;background:rgba(255,255,255,.12)!important;border:1px solid rgba(255,255,255,.30)!important;color:#fff!important}',
    'main section:last-of-type{padding-bottom:48px!important}',
    '.sx-ic{display:inline-flex;align-items:center;justify-content:center;width:34px;height:34px;border-radius:12px;background:rgba(255,138,31,.16);border:1px solid rgba(255,138,31,.42);backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px);margin-inline-end:10px;vertical-align:middle;color:#FF8A1F}',
    '.sx-ic svg{width:18px;height:18px;stroke:currentColor;fill:none;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}',
    '.sx-b.sx-anim{transform:translateX(26px)}',
    '.sx-d.sx-anim{transform:translateY(14px) scale(.985)}',
  ].join('\n');

  function addCSS() {
    if (document.getElementById('sx-css')) return;
    var s = document.createElement('style');
    s.id = 'sx-css'; s.textContent = CSS;
    (document.head || document.documentElement).appendChild(s);
  }

  var ICONS = [
    [/قصص|قصة|ميدان/, 'M7 7h4v4a5 5 0 0 1-4 5M15 7h4v4a5 5 0 0 1-4 5'],
    [/اكتب|استشار|حالة|طلب|نموذج|فورم/, 'M5 4h14v17H5zM9 4V3h6v1M9 10h6M9 14h4'],
    [/مرض|أمراض|إصاب|آف/, 'M12 3l7 3v6c0 5-3 7-7 9-4-2-7-4-7-9V6zM9 12l2 2 4-4'],
    [/فيديو|مشاهدة/, 'M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM10 9l6 3-6 3z'],
    [/مكتبة|كتاب|مرجع/, 'M4 5a2 2 0 0 1 2-2h12v18H6a2 2 0 0 1-2-2zM8 3v18'],
    [/برنامج|برامج|خطة|جدول|مواعيد/, 'M3 5h18v16H3zM8 3v4M16 3v4M3 11h18'],
    [/تواصل|اتصال|واتساب|هاتف|راسل/, 'M6 3h3l2 5-2.5 1.5a12 12 0 0 0 6 6L16 13l5 2v3a2 2 0 0 1-2.2 2A17 17 0 0 1 4 5.2 2 2 0 0 1 6 3Z'],
    [/متجر|منتج|شراء|سعر|أسعار/, 'M6 8h12l-1 12H7zM9 8a3 3 0 0 1 6 0'],
    [/خدم|أداة|مكافحة|رش/, 'M12 9a3 3 0 1 0 0 6 3 3 0 0 0 0-6zM12 3v3M12 18v3M3 12h3M18 12h3M5.6 5.6l2.1 2.1M16.3 16.3l2.1 2.1M18.4 5.6l-2.1 2.1M7.7 16.3l-2.1 2.1'],
    [/محصول|محاصيل|زرع|نبات|أرض/, 'M20 4c0 9-5.5 15-14 15M6 20c0-6 4-11 10-13']
  ];
  var VARS = ['sx-a', 'sx-b', 'sx-c', 'sx-d', 'sx-e'];

  function iconFor(t) {
    for (var i = 0; i < ICONS.length; i++) { if (ICONS[i][0].test(t)) return ICONS[i][1]; }
    return ICONS[ICONS.length - 1][1];
  }
  function hash(s) { var h = 0; for (var i = 0; i < s.length; i++) { h = (h * 31 + s.charCodeAt(i)) | 0; } return Math.abs(h); }

  function run() {
    addCSS();
    var main = document.querySelector('main') || document.body;
    function pick(root) {
      return [].slice.call(root.querySelectorAll('section,.sv-sec,.sv-cta')).filter(function (s) {
        return !s.closest('.ih') && !s.closest('header') && !s.closest('footer') && !s.classList.contains('ih');
      });
    }
    var secs = pick(main);
    if (!secs.length) { secs = pick(document.body); }
    var last = -1;
    secs.forEach(function (sec) {
      if (sec.getAttribute('data-sx')) return;
      sec.setAttribute('data-sx', '1');
      var h = sec.querySelector('h2,h3');
      var txt = (h ? h.textContent : sec.textContent || '').trim().slice(0, 80);
      var v = hash(txt) % VARS.length;
      if (v === last) { v = (v + 1) % VARS.length; }
      last = v;
      sec.classList.add('sx-sec', VARS[v]);
      if (getComputedStyle(sec).position === 'static') { sec.style.position = 'relative'; }
      var dec = document.createElement('div');
      dec.className = 'sx-dec'; dec.setAttribute('aria-hidden', 'true');
      sec.insertBefore(dec, sec.firstChild);
    });
  }
  if (document.readyState === 'loading') { document.addEventListener('DOMContentLoaded', run); } else { run(); }
  [600, 1800, 4000].forEach(function (t) { setTimeout(run, t); });
})();
