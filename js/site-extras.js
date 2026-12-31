/* car-all.js — نظام الكروت من الجنب على كل صفحات الموقع
   كارت كامل + جزء من اللي بعده · سهم · أرقام صفحات · عرض المزيد · زجاج شفاف ونص أبيض كبير.
   مفيش حذف لأي محتوى أو لينك، والجداول مش بتتحول كروت. */
(function () {
  if (window.__carAll) return; window.__carAll = 1;
  var AR = '٠١٢٣٤٥٦٧٨٩';
  function ar(n) { return String(n).replace(/[0-9]/g, function (d) { return AR[+d]; }); }

  var CSS = [
    '.car-track.car-track{display:flex!important;flex-wrap:nowrap!important;overflow-x:auto!important;overflow-y:hidden!important;gap:12px!important;scroll-snap-type:x mandatory!important;scroll-behavior:smooth;-webkit-overflow-scrolling:touch;padding:2px 2px 8px!important;scrollbar-width:none;overscroll-behavior-x:contain}',
    '.car-track.car-track::-webkit-scrollbar{display:none}',
    '.car-track.car-track{-webkit-mask-image:linear-gradient(90deg,transparent 0,#000 10px,#000 calc(100% - 10px),transparent 100%);mask-image:linear-gradient(90deg,transparent 0,#000 10px,#000 calc(100% - 10px),transparent 100%)}',
    '.car-track.car-track>*{flex:0 0 88%!important;max-width:88%!important;min-width:0!important;scroll-snap-align:center!important;background:linear-gradient(180deg,rgba(255,255,255,.20),rgba(6,22,16,.34))!important;border:1px solid rgba(255,255,255,.55)!important;border-radius:18px!important;padding:13px 14px 11px!important;overflow:hidden!important;-webkit-backdrop-filter:blur(9px) saturate(1.15)!important;backdrop-filter:blur(9px) saturate(1.15)!important;box-shadow:0 8px 22px -18px rgba(0,0,0,.45),inset 0 1px 0 rgba(255,255,255,.32)!important;color:#fff!important}',
    '.car-track.car-track>* h1,.car-track.car-track>* h2,.car-track>* h3,.car-track>* p,.car-track>* li,.car-track>* b,.car-track>* strong,.car-track>* span{line-height:1.4!important;margin-top:1px!important;margin-bottom:1px!important}','.hg-bar .hg-logo{max-width:48vw!important;min-width:0!important;overflow:hidden!important}','@media (max-width:430px){.hg-bar .hg-logo .hg-ln u{display:none!important}.hg-bar .hg-logo .hg-ln i{font-size:9.5px!important;letter-spacing:0!important}.hg-bar .hg-logo .hg-ln b{font-size:15px!important}}','.car-track.car-track>* h1,.car-track>* h2,.car-track.car-track>* h3,.car-track>* h4,.car-track.car-track>* p,.car-track>* li,.car-track>* b,.car-track>* strong,.car-track>* .ct-t b,.car-track>* .ct-t i,.car-track>* .cr-body h3,.car-track>* .cr-type{color:#fff!important;text-shadow:0 1px 2px rgba(0,0,0,.98),0 2px 5px rgba(0,0,0,.92),0 3px 12px rgba(0,0,0,.82),0 6px 26px rgba(0,0,0,.66)!important;font-weight:800!important}',
    '.car-track.car-track>* h3,.car-track>* .ct-t b{font-size:16.5px!important;line-height:1.45!important;font-weight:900!important}',
    '.car-track.car-track>* p,.car-track>* .ct-t i,.car-track>* .cr-type{font-size:13.5px!important;line-height:1.75!important}',
    '.car-track.car-track>* img{max-width:100%}',
    '@media(min-width:820px){.car-track.car-track>*{flex-basis:31%!important;max-width:31%!important}}',
    '.car-track.car-track.car-open{display:grid!important;grid-template-columns:repeat(auto-fill,minmax(230px,1fr))!important;overflow:visible!important}',
    '.car-track.car-track.car-open>*{flex:none!important;max-width:none!important}',
    '.car-track.car-track>*{transition:opacity .18s ease}',
    '.car-track.car-ready>*:not(.car-on) h1,.car-track.car-ready>*:not(.car-on) h2,.car-track.car-ready>*:not(.car-on) h3,.car-track.car-ready>*:not(.car-on) h4,.car-track.car-ready>*:not(.car-on) p,.car-track.car-ready>*:not(.car-on) .ct-t,.car-track.car-ready>*:not(.car-on) .cr-body{opacity:0!important;pointer-events:none!important}',
    'html body .hg-ic,html body .hg-menu,html body .hg-tools>a.hg-ic,html body .hg-tools>button{min-width:44px!important;min-height:44px!important;display:inline-flex!important;align-items:center!important;justify-content:center!important}',
    'html body .hg-ic svg,html body .hg-menu svg{width:20px!important;height:20px!important}',
    '.car-track.car-track>*{position:relative}',
    '.car-track.car-track.car-ready:not(.car-open)>*:not(.car-on)::after{content:"";position:absolute;inset:0;z-index:5;border-radius:18px;background:linear-gradient(180deg,rgba(6,22,16,.22),rgba(6,22,16,.34))}',
    '.car-pager{display:flex;gap:7px;justify-content:center;align-items:center;margin:12px 0 0;flex-wrap:wrap}',
    '.car-pager button{min-width:30px;height:30px;padding:0 4px;border-radius:50%;border:1px solid rgba(255,255,255,.38);background:rgba(8,26,19,.45);color:#fff;font-weight:900;font-size:12px;line-height:1;display:inline-flex;align-items:center;justify-content:center;cursor:pointer;-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px)}',
    '.car-pager button.on{background:#C8A24A;border-color:#C8A24A;color:#1d1503}',
    '.car-pager .car-dots{color:rgba(255,255,255,.6);font-weight:900;font-size:12px;padding:0 2px}',
    '.car-host{position:relative}',
    '.car-arrow{position:absolute;z-index:4;width:34px;height:34px;border-radius:50%;border:1px solid rgba(255,255,255,.45);background:rgba(8,26,19,.55);color:#fff;display:flex;align-items:center;justify-content:center;cursor:pointer;-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px)}',
    '.car-arrow svg{width:16px;height:16px;stroke:#fff;fill:none;stroke-width:2.4;stroke-linecap:round;stroke-linejoin:round}',
    '.car-arrow[disabled]{opacity:.35}',
    '.car-more{display:block;width:max-content;margin:12px auto 0;padding:9px 20px;border-radius:999px;border:1px solid rgba(255,255,255,.42);background:rgba(8,26,19,.45);color:#fff;font-size:13px;font-weight:900;cursor:pointer;-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px)}',
    '.car-more:active{background:rgba(200,162,74,.9);color:#1d1503}'
  ].join('\n');

  var MAP = [
    ['.cards', '.card', 0], ['.cg', '.cc', 0], ['.cr-cards', '.cr-card', 0], ['.am-cards', '.am-card', 0],
    ['.pg-cards', '.pg-card', 0], ['.pg-grid', '.pg-card', 0], ['.ms-grid', '.ms-card', 0],
    ['.sv-grid', '.sv-c', 0], ['.vd-grid', '.vd-card', 0], ['.bk-cards', '.bk-card', 0],
    ['.dx-grid', '.dx-card', 0], ['.cd-grid', '.cd-card', 0], ['.libgrid', '.libcard', 0],
    ['.pt-grid', '.pt-card', 0], ['.fg-cards', '.fg-card', 0], ['.sf-grid', '.sf-card', 0],
    ['.dt2-tiles', '.dt2-tile', 0], ['.grid', '.bk', 0], ['.g5-grid', '.g5row', 0],
    ['.pg-crops', '.pg-crop', 0], ['.ct-rows', '.ct-row', 1], ['.sl-rows', '.sl-row', 1]
  ];

  function injectCSS() {
    if (document.getElementById('car-all-css')) return;
    var st = document.createElement('style');
    st.id = 'car-all-css'; st.textContent = CSS;
    (document.head || document.documentElement).appendChild(st);
  }

  function mediaRatio(items) {
    var n = 0;
    items.forEach(function (it) {
      if (it.querySelector('img') || it.querySelector('.ct-cover') || it.querySelector('[class*=thumb]') || it.querySelector('[class*=img]')) n++;
    });
    return n / items.length;
  }

  function build(track, items, idx) {
    var parent = track.parentNode;
    var isOpen = false;
    if (!parent) return;
    if (getComputedStyle(parent).position === 'static') parent.classList.add('car-host');

    var pager = document.createElement('div');
    pager.className = 'car-pager';
    pager.setAttribute('aria-label', 'التنقل بين الكروت');

    var arrows = null;
    function placeArrows() {
      if (!arrows) return;
      var top = track.offsetTop + Math.max(0, (track.offsetHeight - 34) / 2);
      arrows.forEach(function (a) { a.style.top = top + 'px'; });
    }

    function makeArrow(dir) {
      var b = document.createElement('button');
      b.type = 'button';
      b.className = 'car-arrow ' + dir;
      b.setAttribute('aria-label', dir === 'next' ? 'الكارت اللي بعده' : 'الكارت اللي قبله');
      b.innerHTML = '<svg viewBox="0 0 24 24"><path d="' + (dir === 'next' ? 'M14 5l-7 7 7 7' : 'M10 5l7 7-7 7') + '"/></svg>';
      b.style[dir === 'next' ? 'left' : 'right'] = '4px';
      b.addEventListener('click', function () {
        var w = items[0].offsetWidth + 12;
        track.scrollBy({ left: (dir === 'next' ? -w : w), behavior: 'smooth' });
      });
      return b;
    }

    var buttons = [];
    function renderPager(active) {
      pager.innerHTML = ''; buttons = [];
      var n = items.length;
      function add(i, label) {
        var b = document.createElement('button');
        b.type = 'button'; b.textContent = label || ar(i + 1);
        b.setAttribute('aria-label', 'كارت ' + (i + 1));
        if (i === active) b.classList.add('on');
        b.addEventListener('click', function () { goTo(i); });
        pager.appendChild(b); buttons.push(b);
      }
      function dots() { var s = document.createElement('span'); s.className = 'car-dots'; s.textContent = '…'; pager.appendChild(s); }
      if (n <= 10) { for (var i = 0; i < n; i++) add(i); }
      else {
        add(0);
        if (active > 2) dots();
        for (var j = Math.max(1, active - 1); j <= Math.min(n - 2, active + 1); j++) add(j);
        if (active < n - 3) dots();
        add(n - 1);
      }
    }
    function goTo(i) {
      var t = items[i];
      track.scrollTo({ left: t.offsetLeft - track.offsetLeft - (track.clientWidth - t.offsetWidth) / 2, behavior: 'smooth' });
    }
    function sync() {
      var c = track.scrollLeft + track.clientWidth / 2, best = 0, bd = 1e9;
      items.forEach(function (it, i) {
        var center = it.offsetLeft - track.offsetLeft + it.offsetWidth / 2;
        var d = Math.abs(center - c); if (d < bd) { bd = d; best = i; }
      });
      items.forEach(function (it, i) {
        it.classList.toggle('car-on', i === best);
        if (Math.abs(i - best) > 2) return;
        var open = track.classList.contains('car-open');
        var kids = it.querySelectorAll('*');
        for (var k = 0; k < kids.length; k++) {
          var e = kids[k], cn = (typeof e.className === 'string' ? e.className : '');
          if (e.tagName === 'IMG' || e.tagName === 'PICTURE' || e.tagName === 'SVG') continue;
          if (/img|thumb|cover|cimg|photo|top/.test(cn)) continue;
          if (open || i === best) { if (e.style.visibility) e.style.visibility = ''; }
          else { e.style.visibility = 'hidden'; }
        }
      });
      renderPager(best);
      if (arrows) {
        arrows[0].disabled = track.scrollLeft >= -2;
        arrows[1].disabled = track.scrollLeft <= track.scrollWidth - track.clientWidth + 2;
      }
      placeArrows();
    }

    var more = null;
    if (items.length > 4) {
      more = document.createElement('button');
      more.type = 'button'; more.className = 'car-more'; more.textContent = 'عرض المزيد';
      more.addEventListener('click', function () {
        isOpen = !isOpen;
        track.classList.toggle('car-open', isOpen);
        more.textContent = isOpen ? 'عرض أقل' : 'عرض المزيد';
        pager.style.display = isOpen ? 'none' : '';
        if (arrows) arrows.forEach(function (a) { a.style.display = isOpen ? 'none' : ''; });
        if (!isOpen) sync(); else placeArrows();
      });
    }

    track.classList.add('car-track');
    track.classList.add('car-ready');
    track.setAttribute('data-carall', idx);
    parent.insertBefore(pager, track.nextSibling);
    if (more) parent.insertBefore(more, pager.nextSibling);
    if (window.matchMedia('(min-width:820px)').matches || items.length > 1) {
      arrows = [makeArrow('prev'), makeArrow('next')];
      arrows.forEach(function (a) { parent.appendChild(a); });
    }
    renderPager(0);
    track.addEventListener('scroll', function () { requestAnimationFrame(sync); }, { passive: true });
    window.addEventListener('resize', function () { sync(); }, { passive: true });
    window.addEventListener('load', sync);
    setTimeout(sync, 500); setTimeout(sync, 1500);
  }


  function gharsa() {
    try {
      var a = document.querySelector('.hg-bar .hg-logo');
      if (!a || a.getAttribute('data-gharsa')) return;
      a.setAttribute('data-gharsa', '1');
      var ln = a.querySelector('.hg-ln');
      if (ln) {
        ln.innerHTML = '<b>غرسة</b><i>GHARSA</i><u>AGRICULTURE • FARMING &amp; SUSTAINABILITY</u>';
      }
      var img = a.querySelector('img');
      if (img) { img.src = '/images/brand/gharsa-mark.png'; img.alt = 'غرسة GHARSA'; }
    } catch (e) {}
  }


  function bigIcons() {
    try {
      var els = document.querySelectorAll('.hg-bar .hg-tools > a, .hg-bar .hg-tools > button');
      Array.prototype.forEach.call(els, function (e) {
        var cn = (e.className || '');
        if (/hg-cta|hg-free-cta|hg-lang/.test(cn)) return;
        e.style.setProperty('min-width', '44px', 'important');
        e.style.setProperty('min-height', '44px', 'important');
        e.style.setProperty('display', 'inline-flex', 'important');
        e.style.setProperty('align-items', 'center', 'important');
        e.style.setProperty('justify-content', 'center', 'important');
        var svg = e.querySelector('svg');
        if (svg) { svg.style.setProperty('width', '20px', 'important'); svg.style.setProperty('height', '20px', 'important'); }
      });
    } catch (err) {}
  }


  function scrimPass() {
    try {
      var els = document.querySelectorAll('body [class]');
      var n = 0, max = 2500;
      for (var i = 0; i < els.length && n < max; i++) {
        var e = els[i];
        if (e.hasAttribute('data-car-scrim')) {
          e.style.setProperty('background', 'linear-gradient(180deg,rgba(6,22,16,.09),rgba(6,22,16,.17))', 'important');
          continue;
        }
        var cs = getComputedStyle(e);
        if (cs.backgroundColor === 'rgba(0, 0, 0, 0)' || cs.backgroundColor === 'transparent') continue;
        var m = cs.backgroundColor.match(/rgba?\(([^)]+)\)/);
        if (!m) continue;
        var parts = m[1].split(',').map(function (x) { return parseFloat(x); });
        var a = parts.length > 3 ? parts[3] : 1;
        if (a <= 0.02 || a >= 0.34) continue;
        var white = (parts[0] > 200 && parts[1] > 200 && parts[2] > 200);

        if (!(e.textContent || '').trim()) continue;
        e.setAttribute('data-car-scrim', '1');
        e.style.setProperty('background', 'linear-gradient(180deg,rgba(6,22,16,.09),rgba(6,22,16,.17))', 'important');
        if (!/blur/.test(cs.backdropFilter || '')) {
          e.style.setProperty('-webkit-backdrop-filter', 'blur(7px) saturate(1.1)', 'important');
          e.style.setProperty('backdrop-filter', 'blur(7px) saturate(1.1)', 'important');
        }
        var kids = e.querySelectorAll('*');
        for (var ki = 0; ki < kids.length && ki < 60; ki++) {
          var ks = getComputedStyle(kids[ki]);
          var kf = (ks.webkitTextFillColor && ks.webkitTextFillColor !== 'rgb(0, 0, 0)') ? ks.webkitTextFillColor : ks.color;
          var km = kf && kf.match(/rgba?\((\d+),\s*(\d+),\s*(\d+)/);
          if (km && +km[1] > 205 && +km[2] > 205 && +km[3] > 205) {
            kids[ki].style.setProperty('text-shadow', '0 1px 2px rgba(0,0,0,.95),0 2px 7px rgba(0,0,0,.8)', 'important');
          }
        }
        n++;
      }
      return n;
    } catch (err) { return -1; }
  }

  function glassPass() {
    var tracks = document.querySelectorAll('.car-track');
    Array.prototype.forEach.call(tracks, function (tr) {
      Array.prototype.forEach.call(tr.children, function (it) {
        it.style.setProperty('background', 'linear-gradient(180deg,rgba(255,255,255,.14),rgba(6,22,16,.15))', 'important');
        it.style.setProperty('background-color', 'rgba(255,255,255,.03)', 'important');
        it.style.setProperty('-webkit-backdrop-filter', 'blur(8px) saturate(1.15)', 'important');
        it.style.setProperty('backdrop-filter', 'blur(8px) saturate(1.15)', 'important');
        var kids = it.querySelectorAll('*');
        for (var i = 0; i < kids.length && i < 80; i++) {
          var k = kids[i];
          if (!(k.textContent || '').trim()) continue;
          if (k.children.length > 2) continue;
          var ks = getComputedStyle(k);
          var f = (ks.webkitTextFillColor && ks.webkitTextFillColor !== 'rgb(0, 0, 0)') ? ks.webkitTextFillColor : ks.color;
          var m = f && f.match(/rgba?\((\d+),\s*(\d+),\s*(\d+)/);
          if (m && +m[1] > 190 && +m[2] > 190 && +m[3] > 190) {
            k.style.setProperty('color', '#fff', 'important');
            k.style.setProperty('opacity', '1', 'important');
            k.style.setProperty('-webkit-text-fill-color', '#fff', 'important');
            k.style.setProperty('text-shadow', '0 1px 2px rgba(0,0,0,.98),0 2px 5px rgba(0,0,0,.92),0 3px 12px rgba(0,0,0,.8)', 'important');
            k.style.setProperty('font-weight', (parseFloat(ks.fontWeight) < 700 ? '700' : ks.fontWeight), 'important');
            var fs = parseFloat(ks.fontSize) || 12;
            var isHead = /^(H1|H2|H3|H4|B|STRONG)$/.test(k.tagName) || parseFloat(ks.fontWeight) >= 700;
            var minFs = isHead ? 14.5 : 12.5;
            if (fs < minFs) k.style.setProperty('font-size', minFs + 'px', 'important');
          }
        }
      });
    });
  }

  function lumOf(str) {
    var m = str && str.match(/rgba?\((\d+),\s*(\d+),\s*(\d+)/);
    if (!m) return -1;
    return (0.299 * +m[1] + 0.587 * +m[2] + 0.114 * +m[3]) / 255;
  }
  function glassAll() {
    try {
      if (document.querySelector('.fx-bg')) {
        document.documentElement.style.setProperty('background', 'transparent', 'important');
      }
      var els = document.querySelectorAll('body *');
      var lim = Math.min(els.length, 5000);
      for (var i = 0; i < lim; i++) {
        var e = els[i];
        if (/^(SCRIPT|STYLE|SVG|PATH|IMG|VIDEO|IFRAME|CANVAS|INPUT|TEXTAREA|SELECT|OPTION)$/.test(e.tagName)) continue;
        if (/fx-bg|fx-ps|fx-photo|bg-layer/.test(String(e.className || ''))) continue;
        var cs = getComputedStyle(e);
        var bgi = cs.backgroundImage || '';
        var bc = cs.backgroundColor || '';
        var alpha = 1;
        var am = bc.match(/rgba\([^)]*,\s*([\d.]+)\s*\)/);
        if (am) alpha = parseFloat(am[1]);
        var lum = lumOf(/gradient/.test(bgi) ? bgi : bc);
        var darkSolid = (alpha > 0.45 && lum > -1 && lum < 0.42);
        var darkGrad = /gradient/.test(bgi) && lum > -1 && lum < 0.42 && !/^none$/.test(bgi);
        if (!darkSolid && !darkGrad) continue;
        e.setAttribute('data-car-glass', '1');
        var bigBlock = (e.offsetWidth >= window.innerWidth * 0.86 && e.offsetHeight > 220 && e.children.length > 2);
        if (bigBlock) {
          e.style.setProperty('background', 'transparent', 'important');
          e.style.setProperty('background-image', 'none', 'important');
          continue;
        }
        e.style.setProperty('background', 'linear-gradient(180deg,rgba(255,255,255,.17),rgba(255,255,255,.07))', 'important');
        e.style.setProperty('-webkit-backdrop-filter', 'blur(8px) saturate(1.12)', 'important');
        e.style.setProperty('backdrop-filter', 'blur(8px) saturate(1.12)', 'important');
      }
      return document.querySelectorAll('[data-car-glass]').length;
    } catch (err) { return -1; }
  }

  function run() {
    glassAll();
    scrimPass();
    bigIcons();
    gharsa();
    injectCSS();
    var idx = 0, done = [];
    MAP.forEach(function (pair) {
      var hosts = document.querySelectorAll(pair[0]);
      Array.prototype.forEach.call(hosts, function (track) {
        if (track.classList.contains('car-track') || track.hasAttribute('data-carall')) return;
        if (track.hasAttribute('data-car')) return;
        if (done.indexOf(track) !== -1) return;
        var items = Array.prototype.filter.call(track.children, function (el) {
          return el.nodeType === 1 && (!pair[1] || el.matches(pair[1]) || el.matches(pair[1].trim()));
        });
        if (items.length < 3) return;
        if (track.tagName === 'TABLE' || track.closest('table')) return;
        if (pair[2] && mediaRatio(items) < 0.6) return;
        done.push(track);
        try { build(track, items, ++idx); } catch (e) { }
      });
    });
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', run);
  else run();
  window.addEventListener('load', function () { run(); scrimPass(); glassPass(); glassAll(); });
  var __t = 0, __tmr = setInterval(function () { run(); glassPass(); glassAll(); if (++__t > 24) clearInterval(__tmr); }, 800);
  var __s; window.addEventListener('scroll', function () { clearTimeout(__s); __s = setTimeout(function () { scrimPass(); glassPass(); }, 220); }, { passive: true });
  setTimeout(function () { scrimPass(); }, 1200);
  setTimeout(function () { scrimPass(); }, 2600);
})();


(function(){
  if(window.__cropsAll) return; if(!document.getElementById('cr-cards')) return;
  window.__cropsAll=1;
  var DATA=[{"k":"potato","n":"البطاطس"},{"k":"wheat","n":"القمح"},{"k":"rice","n":"الأرز"},{"k":"maize","n":"الذرة"},{"k":"citrus","n":"الموالح"},{"k":"mango","n":"المانجو"},{"k":"grape","n":"العنب"},{"k":"pepper","n":"الفلفل"},{"k":"eggplant","n":"الباذنجان"},{"k":"cucumber","n":"الخيار"},{"k":"strawberry","n":"الفراولة"},{"k":"tomato","n":"الطماطم"},{"k":"onion","n":"البصل"},{"k":"garlic","n":"الثوم"},{"k":"chickpea","n":"الحمص"},{"k":"peanut","n":"الفول السوداني"},{"k":"sunflower","n":"دوار الشمس"},{"k":"cotton","n":"القطن"},{"k":"carrot","n":"الجزر"},{"k":"lettuce","n":"الخس"},{"k":"lentil","n":"العدس"},{"k":"broccoli","n":"البروكلي"},{"k":"cauliflower","n":"القرنبيط"},{"k":"berseem","n":"البرسيم"},{"k":"barley","n":"الشعير"},{"k":"pumpkin","n":"القرع العسلي"},{"k":"zucchini","n":"الكوسة"},{"k":"sesame","n":"السمسم"},{"k":"sugarcane","n":"قصب السكر"},{"k":"guava","n":"الجوافة"},{"k":"soybean","n":"فول الصويا"},{"k":"plum","n":"البرقوق"},{"k":"quince","n":"السفرجل"},{"k":"cabbage","n":"الكرنب"},{"k":"cantaloupe","n":"الكنتالوب"},{"k":"turnip","n":"اللفت"},{"k":"kousa-lub","n":"كوسة اللب"},{"k":"melon-watermelon","n":"البطيخ والشمام"},{"k":"peach","n":"الخوخ"},{"k":"cherimoya","n":"القشطة"},{"k":"minor-fruits","n":"فاكهة محدودة الانتشار"},{"k":"papaya","n":"الباباظ"},{"k":"fig","n":"التين"},{"k":"olive","n":"الزيتون"},{"k":"almond","n":"اللوز"},{"k":"apricot","n":"المشمش"},{"k":"banana","n":"الموز"},{"k":"spinach","n":"السبانخ"},{"k":"seedmelon","n":"بطيخ اللب"},{"k":"apple","n":"التفاح"},{"k":"pomegranate","n":"الرمان"},{"k":"okra","n":"البامية"},{"k":"pea","n":"البسلة"},{"k":"artichoke","n":"الخرشوف"},{"k":"beans","n":"الفاصوليا"},{"k":"faba","n":"الفول البلدي"},{"k":"avocado","n":"الأفوكادو"},{"k":"persimmon","n":"الكاكا"},{"k":"pear","n":"الكمثرى"},{"k":"kiwi","n":"الكيوي"},{"k":"flax","n":"الكتان"},{"k":"sugarbeet","n":"بنجر السكر"},{"k":"hibiscus","n":"الكركديه"},{"k":"cowpea","n":"اللوبيا"},{"k":"pricklypear","n":"التين الشوكي"},{"k":"cycadpalm","n":"نخيل السايكس"},{"k":"sweetpotato","n":"البطاطا"},{"k":"datepalm","n":"النخيل"},{"k":"molokhia","n":"الملوخية"},{"k":"taro","n":"القلقاس"},{"k":"parsley","n":"البقدونس"},{"k":"coriander","n":"الكسبرة"},{"k":"dill","n":"الشبت"},{"k":"arugula","n":"الجرجير"},{"k":"leek","n":"الكرات"},{"k":"celery","n":"الكرفس"},{"k":"chard","n":"السلق"},{"k":"mallow","n":"الخبازي"},{"k":"radish","n":"الفجل"},{"k":"fenugreek","n":"الحلبة"},{"k":"lupin","n":"الترمس"},{"k":"x00","n":"كل المحاصيل"},{"k":"sorghum","n":"الذرة الرفيعة"}];
  var css=document.createElement('style');
  css.textContent=[
   '.ca-wrap{max-width:1100px;margin:26px auto 6px;padding:16px 12px 18px;box-sizing:border-box;direction:rtl;background:linear-gradient(180deg,rgba(4,18,11,.42),rgba(4,18,11,.66));border-radius:18px;-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px);box-shadow:0 8px 30px rgba(0,0,0,.22)}',
   '.ca-h{font:800 21px/1.4 system-ui,-apple-system,"Segoe UI",Tahoma,sans-serif;color:#fff!important;-webkit-text-fill-color:#fff!important;text-shadow:0 2px 10px rgba(0,0,0,.6);margin:0 0 6px}',
   '.ca-sub{font:500 13.5px/1.7 system-ui,-apple-system,Tahoma,sans-serif;color:#e6f6ea!important;-webkit-text-fill-color:#e6f6ea!important;text-shadow:0 1px 6px rgba(0,0,0,.6);margin:0 0 12px}',
   '.ca-in{width:100%;box-sizing:border-box;height:52px;border-radius:14px;border:1px solid rgba(13,43,27,.18);background:#fff;padding:0 16px;font:600 15px/1 system-ui,Tahoma,sans-serif;color:#0d2b1b;outline:none;box-shadow:0 2px 10px rgba(0,0,0,.06)}',
   '.ca-in:focus{border-color:#1f7a45;box-shadow:0 0 0 3px rgba(31,122,69,.15)}',
   '.ca-grid{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0 0}',
   '.ca-c{display:flex;align-items:center;gap:6px;min-height:44px;padding:0 14px;border-radius:12px;text-decoration:none;background:linear-gradient(180deg,rgba(18,96,58,.96),rgba(13,74,44,.96));color:#fff!important;-webkit-text-fill-color:#fff!important;font:700 14px/1.2 system-ui,Tahoma,sans-serif;box-shadow:0 2px 8px rgba(0,0,0,.18)}',
   '.ca-c:active{transform:scale(.97)}',
   '.ca-c i{font-style:normal;opacity:.75;font-size:12px}',
   '.ca-none{display:none!important}',
   '.ca-empty{display:none;margin:14px 0 0;font:600 14px/1.6 system-ui,Tahoma,sans-serif;color:#3c5a48}'
  ].join('\n');
  document.head.appendChild(css);
  var wrap=document.createElement('section');
  wrap.className='ca-wrap'; wrap.id='ca-all-crops';
  var chips=DATA.map(function(d){return '<a class="ca-c" href="/amrad-crop-'+d.k+'">'+d.n+'<i>‹</i></a>';}).join('');
  wrap.innerHTML='<h2 class="ca-h">كل المحاصيل</h2><p class="ca-sub">دوّر على محصولك وافتح دليل أمراضه وبرنامجه مباشرة</p>'+
    '<input class="ca-in" id="ca-q" type="search" placeholder="اكتب اسم المحصول… مثل: طماطم" autocomplete="off">'+
    '<div class="ca-grid" id="ca-g">'+chips+'</div><p class="ca-empty" id="ca-e">مفيش محصول بالاسم ده. جرّب كلمة تانية.</p>';
  var grid=document.getElementById('cr-cards');
  var sec=grid.closest('section')||grid.parentElement;
  if(sec&&sec.parentNode){sec.parentNode.insertBefore(wrap,sec);}else{document.body.appendChild(wrap);}
  var q=document.getElementById('ca-q');
  q.addEventListener('input',function(){
    var v=(q.value||'').trim(); var shown=0;
    var links=wrap.querySelectorAll('.ca-c');
    for(var i=0;i<links.length;i++){
      var t=links[i].textContent;
      var ok=!v||t.indexOf(v)>-1;
      links[i].classList.toggle('ca-none',!ok); if(ok)shown++;
    }
    document.getElementById('ca-e').style.display=shown?'none':'block';
  });
})();

/* ===== شريط البحث الموحّد على أي صفحة ناقصها ===== */
(function(){
  if(window.__atsLoader) return; window.__atsLoader=1;
  function need(){
    if(document.querySelector('.ats-wrap')) return false;
    if(document.querySelector('script[src*="agro-topsearch.js"]')) return false;
    return true;
  }
  function load(){
    if(!need()) return;
    var s=document.createElement('script'); s.src='/js/agro-topsearch.js'; s.defer=true;
    document.head.appendChild(s);
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',function(){setTimeout(load,60);});
  else setTimeout(load,60);
  setTimeout(load,1800); setTimeout(load,4000);
})();
