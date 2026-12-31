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
    '.car-track.car-track>* h1,.car-track.car-track>* h2,.car-track>* h3,.car-track>* p,.car-track>* li,.car-track>* b,.car-track>* strong,.car-track>* span{line-height:1.4!important;margin-top:1px!important;margin-bottom:1px!important}','','@media (max-width:430px){','.car-track.car-track>* h1,.car-track>* h2,.car-track.car-track>* h3,.car-track>* h4,.car-track.car-track>* p,.car-track>* li,.car-track>* b,.car-track>* strong,.car-track>* .ct-t b,.car-track>* .ct-t i,.car-track>* .cr-body h3,.car-track>* .cr-type{color:#fff!important;text-shadow:0 1px 2px rgba(0,0,0,.98),0 2px 5px rgba(0,0,0,.92),0 3px 12px rgba(0,0,0,.82),0 6px 26px rgba(0,0,0,.66)!important;font-weight:800!important}',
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
    '.car-more:active{background:rgba(200,162,74,.9);color:#1d1503}',
    '.sp-hint{display:none!important}',
    '.aghero-stats,.bkx-cat b{display:none!important}'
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
      if (items[best]) { try { track.style.setProperty('height', items[best].offsetHeight + 'px', 'important'); } catch (e) {} }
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
      var a = document.querySelector('');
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
      var els = document.querySelectorAll('');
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
      var __photo = !!document.querySelector('.fx-bg');
      if (__photo) {
        document.documentElement.style.setProperty('background', '#04140e', 'important');
      }
      if (!__photo) return 0;
      var els = document.querySelectorAll('body *');
      var lim = Math.min(els.length, 5000);
      for (var i = 0; i < lim; i++) {
        var e = els[i];
        if (/^(HTML|BODY|SCRIPT|STYLE|SVG|PATH|IMG|VIDEO|IFRAME|CANVAS|INPUT|TEXTAREA|SELECT|OPTION)$/.test(e.tagName)) continue;
        if (/fx-bg|fx-ps|fx-photo|bg-layer/.test(String(e.className || ''))) continue;
        var cs = getComputedStyle(e);
        var bgi = cs.backgroundImage || '';
        var bc = cs.backgroundColor || '';
        var alpha = 1;
        var am = bc.match(/rgba\([^)]*,\s*([\d.]+)\s*\)/);
        if (am) alpha = parseFloat(am[1]);
        var lum = lumOf(isGrad ? bgi : bc);
        var darkSolid = (alpha > 0.45 && lum > -1 && lum < 0.42);
        var darkGrad = /gradient/.test(bgi) && lum > -1 && lum < 0.42 && !/^none$/.test(bgi);
        if (!darkSolid && !darkGrad) continue;
        e.setAttribute('data-car-glass', '1');
        var bigBlock = (e.offsetWidth >= window.innerWidth * 0.86 && e.offsetHeight > 260) || (e.offsetHeight > 380 && e.children.length > 1);
        if (bigBlock) {
          e.style.setProperty('background', 'linear-gradient(180deg,rgba(255,255,255,.13),rgba(255,255,255,.05))', 'important');
          e.style.setProperty('-webkit-backdrop-filter', 'blur(6px) saturate(1.05)', 'important');
          e.style.setProperty('backdrop-filter', 'blur(6px) saturate(1.05)', 'important');
          continue;
        }
        e.style.setProperty('background', 'linear-gradient(180deg,rgba(255,255,255,.17),rgba(255,255,255,.07))', 'important');
        e.style.setProperty('-webkit-backdrop-filter', 'blur(8px) saturate(1.12)', 'important');
        e.style.setProperty('backdrop-filter', 'blur(8px) saturate(1.12)', 'important');
      }
      return document.querySelectorAll('[data-car-glass]').length;
    } catch (err) { return -1; }
  }

  function refCard() {
    var items = document.querySelectorAll('.car-track > *');
    Array.prototype.forEach.call(items, function (it) {
      it.style.setProperty('background', 'linear-gradient(180deg,rgba(255,255,255,.24),rgba(255,255,255,.09))', 'important');
      it.style.setProperty('border', '1.5px solid rgba(255,255,255,.62)', 'important');
      it.style.setProperty('box-shadow', 'inset 0 1px 0 rgba(255,255,255,.55), 0 12px 26px -20px rgba(0,0,0,.6)', 'important');
      it.style.setProperty('border-radius', '18px', 'important');
      it.style.setProperty('padding', '16px 16px 14px', 'important');
      it.style.setProperty('-webkit-backdrop-filter', 'blur(12px) saturate(1.1)', 'important');
      it.style.setProperty('backdrop-filter', 'blur(12px) saturate(1.1)', 'important');
      Array.prototype.forEach.call(it.querySelectorAll('.vicon'), function (x) { x.remove(); });
      var ic = document.createElement('span');
      ic.className = 'vicon';
      ic.setAttribute('style', 'float:right;width:34px;height:34px;border-radius:10px;border:1px solid rgba(255,255,255,.35);display:flex;align-items:center;justify-content:center;margin:0 0 8px 10px;background:rgba(255,255,255,.07)');
      ic.innerHTML = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M12 21c4-2 7-5.5 7-10V6l-7-3-7 3v5c0 4.5 3 8 7 10z"/><path d="M12 8v6"/><path d="M9.5 11.5h5"/></svg>';
      it.insertBefore(ic, it.firstChild);
      var h = it.querySelector('h3');
      if (h) { h.style.setProperty('color', '#fff', 'important'); h.style.setProperty('-webkit-text-fill-color', '#fff', 'important'); h.style.setProperty('font-size', '16.5px', 'important'); h.style.setProperty('font-weight', '800', 'important'); h.style.setProperty('margin', '0 0 2px', 'important'); }
      var sub = it.querySelector('.ms-act');
      if (sub) { sub.style.setProperty('color', '#fff', 'important'); sub.style.setProperty('-webkit-text-fill-color', '#fff', 'important'); sub.style.setProperty('font-size', '12px', 'important'); sub.style.setProperty('opacity', '1', 'important'); sub.style.setProperty('font-weight', '500', 'important'); sub.style.setProperty('margin', '0 0 8px', 'important'); }
      Array.prototype.forEach.call(it.querySelectorAll('dl > div'), function (r) {
        r.style.setProperty('display', 'flex', 'important');
        r.style.setProperty('justify-content', 'flex-start', 'important');
        r.style.setProperty('align-items', 'baseline', 'important');
        r.style.setProperty('gap', '6px', 'important');
        r.style.setProperty('padding', '2px 0', 'important');
        r.style.setProperty('border-bottom', '1px solid rgba(255,255,255,.12)', 'important');
      });
      Array.prototype.forEach.call(it.querySelectorAll('dt'), function (d) {
        d.style.setProperty('font-size', '11.5px', 'important');
        d.style.setProperty('font-weight', '500', 'important');
        d.style.setProperty('opacity', '.8', 'important');
        d.style.setProperty('flex', '0 0 auto', 'important');
        d.style.setProperty('width', 'auto', 'important');
        d.style.setProperty('color', '#fff', 'important');
        d.style.setProperty('-webkit-text-fill-color', '#fff', 'important');
      });
      Array.prototype.forEach.call(it.querySelectorAll('dd'), function (d) {
        d.style.setProperty('font-size', '12.5px', 'important');
        d.style.setProperty('font-weight', '700', 'important');
        d.style.setProperty('margin', '0', 'important');
        d.style.setProperty('text-align', 'right', 'important');
        d.style.setProperty('flex', '0 0 auto', 'important');
        d.style.setProperty('width', 'auto', 'important');
        d.style.setProperty('max-width', '70%', 'important');
      });
    });
  }

  function noStats() {
    try {
      var els = document.querySelectorAll('.aghero-p, .aghero-badge, .ms-count, .count, [data-count]');
      Array.prototype.forEach.call(els, function (e) {
        var t = e.textContent || '';
        var n = t.replace(/[٠-٩]{2,}\s*مستحضر/g, 'كل مستحضر').replace(/\d{3,}\s*مستحضر/g, 'كل مستحضر');
        if (n !== t) {
          if (e.children.length === 0) { e.textContent = n; }
          else {
            Array.prototype.forEach.call(e.childNodes, function (cn) {
              if (cn.nodeType === 3) {
                var ct = cn.nodeValue || '';
                var cv = ct.replace(/[٠-٩]{2,}\s*مستحضر/g, 'كل مستحضر').replace(/\d{3,}\s*مستحضر/g, 'كل مستحضر');
                if (cv !== ct) cn.nodeValue = cv;
              }
            });
          }
        }
      });
      Array.prototype.forEach.call(document.querySelectorAll('.sv-ssub, .bkx-sub'), function (e) {
        var t0 = (e.textContent || '');
        if (/[٠-٩0-9]/.test(t0) && (t0.match(/·/g) || []).length >= 2) e.style.setProperty('display', 'none', 'important');
      });
      Array.prototype.forEach.call(document.querySelectorAll('.gh span, .gh b, .bkx-cat b, .bkx-cat span'), function (e) {
        var ft = (e.textContent || '').trim();
        if (/^[٠-٩0-9]+\s*ملف$/.test(ft)) { e.style.setProperty('display', 'none', 'important'); return; }
      });
      Array.prototype.forEach.call(document.querySelectorAll('.gh span, .bkx-cat b, .sv-k2 i'), function (e) {
        var t = (e.textContent || '').trim();
        if (/^[٠-٩0-9]+\s*\S+$/.test(t)) e.style.setProperty('display', 'none', 'important');
      });
      var strip = document.querySelectorAll('.sv-h2, .sv-ssub, .sv-k2');
      Array.prototype.forEach.call(strip, function (e) {
        if (e.children.length) return;
        var t = e.textContent || '';
        var n = t.replace(/[٠-٩0-9]+/g, '').replace(/\s*·\s*·\s*/g, ' · ').replace(/\s{2,}/g, ' ').replace(/^\s*·\s*|\s*·\s*$/g, '').trim();
        if (n && n !== t.trim()) e.textContent = n;
      });
    } catch (err) {}
  }


  /* ===== طبقة الصورة + توحيد الزجاج: أي خلفية غامقة مصمتة تتحول شفاف ===== */
  var UCSS = [
    'html,body{background:#04140e!important}',
    'body>*:not(#gx-bg):not(script):not(style):not(link){position:relative;z-index:1}',
    '.sv-scrim,.am-veil,.bk-veil,.fx-veil,.aghero-scrim,.hero-veil,.hero-scrim,.sv-overlay{background:linear-gradient(180deg,rgba(4,20,14,.50) 0%,rgba(4,20,14,.34) 55%,rgba(4,20,14,.24) 100%)!important}',
    '.sv-hero,.am-hero,.bk-hero{background:transparent!important;background-image:none!important}',
    '.sv-sec,.sv-cta{background:transparent!important;background-image:none!important;backdrop-filter:none!important;-webkit-backdrop-filter:none!important}',
    '.car-track.car-track>*{height:auto!important;min-height:0!important;padding:14px!important;box-sizing:border-box!important;background:linear-gradient(180deg,rgba(255,255,255,.20),rgba(255,255,255,.08))!important;border:1.5px solid rgba(255,255,255,.46)!important;box-shadow:0 10px 26px -18px rgba(0,0,0,.65),inset 0 1px 0 rgba(255,255,255,.32)!important}',
    '.ct-row,.card,.lnk,.bk,.box,.sec,.stat,.svc-card,.rf,.dt2-tile,.thumb,.am-tr,.gal-card,.sl-row,.calc-card,.bk-card,.bkx-item{background:rgba(255,255,255,.17)!important;background-image:none!important;border-color:rgba(255,255,255,.30)!important;backdrop-filter:blur(12px) saturate(1.2)!important;-webkit-backdrop-filter:blur(12px) saturate(1.2)!important}',
    '.car-track.car-track>* *{max-width:100%!important;box-sizing:border-box!important;overflow-wrap:break-word!important;word-break:break-word!important}',
    '.car-track.car-track{align-items:flex-start!important;height:auto!important;min-height:0!important}',
    '.car-host.car-host{height:auto!important;min-height:0!important}',
    '.hero h1{font-size:clamp(32px,9.4vw,56px)!important;font-weight:900!important;line-height:1.04!important;letter-spacing:-.5px!important;margin-top:14px!important}',
    '.hero h1 em{font-size:inherit!important;color:#6FC24A!important;-webkit-text-fill-color:#6FC24A!important;text-shadow:0 2px 10px rgba(0,0,0,.55)!important;margin-top:6px!important;line-height:1.06!important}',
    '.hero .gx-curve{display:block;width:min(78%,320px);height:auto;margin:8px 0 4px}',
    '.hero .lead{font-size:15.5px!important;line-height:1.8!important;color:#fff!important;max-width:34ch!important}',
    '.hero .lead .gx-or{display:block!important;color:#F5720B!important;-webkit-text-fill-color:#F5720B!important;font-weight:900!important;font-size:19px!important;line-height:1.5!important;margin-top:8px!important;text-shadow:0 2px 10px rgba(0,0,0,.55)!important}',
    '.aghero-badge svg,.aghero-btn svg,.car-track p>svg,.car-track h1>svg,.car-track h2>svg,.car-track h3>svg,.car-track h4>svg,.car-track a>svg,.car-track span>svg,.car-track button>svg{width:18px!important;height:18px!important;min-width:0!important;min-height:0!important;flex:0 0 auto!important;align-self:center!important}',
    '.car-track.car-track>*{justify-content:flex-start!important;align-content:flex-start!important;align-self:flex-start!important}',
    '.car-track.car-track>*>p,.car-track.car-track>*>h1,.car-track.car-track>*>h2,.car-track.car-track>*>h3,.car-track.car-track>*>h4,.car-track.car-track>*>.foot,.car-track.car-track>*>.cr-body{flex:0 0 auto!important;height:auto!important;min-height:0!important;align-self:stretch!important}',
    '.car-track.car-track>* .top{position:static!important;inset:auto!important;margin:0 0 6px!important;height:auto!important}.car-track.car-track>* .top *{position:static!important}.car-track.car-track>* .card,.car-track.car-track>* .bk-card,.car-track.car-track>* .cc{height:auto!important;min-height:0!important}',
    '.car-track.car-track>* h3,.car-track>* h2,.car-track>* h1{white-space:normal!important;text-align:center!important;margin-inline:0!important}'
  ].join('\n');


  /* ===== اعتراض أي سكربت في الصفحة بيحط خلفية غامقة مصمتة inline ===== */
  var __layerStyle = null;
  function patchSetProp() {
    try {
      var proto = window.CSSStyleDeclaration && window.CSSStyleDeclaration.prototype;
      if (!proto || proto.__glassPatched) return;
      proto.__glassPatched = 1;
      var orig = proto.setProperty;
      var DARK = /^#(0b2118|0f2a21|08201a|0b2e22|0d2b1b|04140e|05170f|06160f|052019|0a2018)$/i;
      function isDarkSolid(v) {
        if (!v) return false;
        v = String(v).trim();
        if (DARK.test(v)) return true;
        if (/gradient/i.test(v)) {
          var g = v.match(/rgba?\((\d+),\s*(\d+),\s*(\d+)/);
          if (!g) return false;
          return (0.299 * +g[1] + 0.587 * +g[2] + 0.114 * +g[3]) / 255 < 0.46;
        }
        var m = v.match(/^rgba?\((\d+),\s*(\d+),\s*(\d+)(?:,\s*([\d.]+))?\)$/);
        if (!m) return false;
        var a = m[4] === undefined ? 1 : parseFloat(m[4]);
        var l = (0.299 * +m[1] + 0.587 * +m[2] + 0.114 * +m[3]) / 255;
        return a > 0.45 && l < 0.46;
      }
      proto.setProperty = function (p, v, pr) {
        try {
          if (__layerStyle && this === __layerStyle) return orig.call(this, p, v, pr);
          var prop = String(p || '').toLowerCase();
          if (prop === 'background-image' && String(v).trim() === 'none') return;
          if (prop === 'background' || prop === 'background-color') {
            if (isDarkSolid(v)) {
              return orig.call(this, prop, prop === 'background-color'
                ? 'rgba(255,255,255,.09)'
                : 'linear-gradient(180deg,rgba(255,255,255,.16),rgba(255,255,255,.06))', pr || 'important');
            }
          }
        } catch (e) {}
        return orig.call(this, p, v, pr);
      };
    } catch (e) {}
  }
  patchSetProp();

  function unifyCSS() {
    var st = document.getElementById('unify-glass-css');
    if (!st) {
      st = document.createElement('style');
      st.id = 'unify-glass-css';
      (document.head || document.documentElement).appendChild(st);
    }
    st.textContent = UCSS;
  }

  function svgCap() {
    try {
      var list = document.querySelectorAll('.aghero-badge svg,.aghero-btn svg,.car-track p>svg,.car-track h1>svg,.car-track h2>svg,.car-track h3>svg,.car-track h4>svg,.car-track a>svg,.car-track span>svg,.car-track button>svg');
      for (var i = 0; i < list.length; i++) {
        var s2 = list[i];
        if (s2.getAttribute('data-gxcap') === '1') continue;
        s2.setAttribute('data-gxcap', '1');
        s2.style.setProperty('width', '18px', 'important');
        s2.style.setProperty('height', '18px', 'important');
        s2.style.setProperty('flex', '0 0 auto', 'important');
      }
    } catch (e) {}
  }
  var GX_HERO_CSS = [
    '.hero{position:relative!important;background:#0b2418 url(/images/hero-home.webp) center 55%/cover no-repeat!important;box-shadow:none!important;overflow:hidden!important}',
    '.hero-in{grid-template-columns:1fr!important;padding:0!important;background:none!important;border:0!important;backdrop-filter:none!important;-webkit-backdrop-filter:none!important;box-shadow:none!important}',
    '.hero-in>.kmark{display:none!important}',
    '.hero-txt{background:none!important;border:0!important}',
    '.hero-txt>.pill,.hero-txt>h1,.hero-txt>.lead{display:none!important}',
    '.gx-hero{display:flex!important;flex-direction:column!important;align-items:flex-start!important;gap:0!important;width:100%!important;box-sizing:border-box!important;padding:26px 0 72px!important;border-radius:0!important;background:transparent!important;border:0!important;box-shadow:none!important;backdrop-filter:none!important;-webkit-backdrop-filter:none!important}',
    '.gx-hero{position:relative!important;isolation:isolate!important}',
    '.gx-hero::before{content:""!important;position:absolute!important;top:-34px!important;bottom:-34px!important;left:-34px!important;right:-34px!important;background:rgba(255,255,255,.08)!important;border:0!important;border-radius:0!important;box-shadow:none!important;backdrop-filter:blur(7px) saturate(1.18)!important;-webkit-backdrop-filter:blur(7px) saturate(1.18)!important;pointer-events:none!important;z-index:-1!important;-webkit-mask-image:linear-gradient(180deg,rgba(0,0,0,0) 0%,#000 5%,#000 95%,rgba(0,0,0,0) 100%),linear-gradient(90deg,rgba(0,0,0,0) 0%,#000 7%,#000 93%,rgba(0,0,0,0) 100%)!important;-webkit-mask-composite:source-in!important;mask-image:linear-gradient(180deg,rgba(0,0,0,0) 0%,#000 14%,#000 86%,rgba(0,0,0,0) 100%),linear-gradient(90deg,rgba(0,0,0,0) 0%,#000 10%,#000 90%,rgba(0,0,0,0) 100%)!important;mask-composite:intersect!important}',
    '.gx-pill{display:inline-flex!important;align-items:center!important;gap:8px!important;text-align:right!important;font-size:12px!important;font-weight:800!important;color:#fff!important;-webkit-text-fill-color:#fff!important;background:rgba(255,255,255,.14)!important;border:1px solid rgba(255,255,255,.45)!important;border-radius:999px!important;padding:7px 14px!important;backdrop-filter:blur(10px)!important;text-shadow:none!important}',
    '.gx-pill svg{width:15px!important;height:15px!important;stroke:#fff!important;fill:none!important;stroke-width:1.9!important}',
    '.gx-h1{margin:14px 0 0!important;text-align:right!important;font-size:clamp(46px,15.4vw,76px)!important;line-height:.98!important;font-weight:900!important;letter-spacing:-1.6px!important;color:#fff!important;-webkit-text-fill-color:#fff!important;text-shadow:0 4px 22px rgba(0,0,0,.72),0 1px 3px rgba(0,0,0,.55)!important}',
    '.gx-h1 .gx-l1{display:block!important;color:#fff!important;-webkit-text-fill-color:#fff!important}',
    '.gx-h1 .gx-l2{display:block!important;font-style:normal!important;font-size:1.04em!important;line-height:1.02!important;color:#5FD24A!important;-webkit-text-fill-color:#5FD24A!important;text-shadow:0 3px 16px rgba(0,0,0,.5)!important;margin-top:2px!important}',
    '.gx-curve{display:block!important;width:min(88%,340px)!important;height:auto!important;margin:4px 0 0!important}',
    '.gx-sub{text-align:right!important;white-space:nowrap!important;font-size:19px!important;letter-spacing:-.2px!important;font-weight:900!important;color:#fff!important;-webkit-text-fill-color:#fff!important;margin:16px 0 0!important;line-height:1.45!important;text-shadow:0 3px 16px rgba(0,0,0,.78),0 1px 3px rgba(0,0,0,.6)!important}',
    '.gx-sub b{color:#FF8A1F!important;-webkit-text-fill-color:#FF8A1F!important;font-size:1.1em!important;font-weight:900!important;text-shadow:0 3px 14px rgba(0,0,0,.92),0 1px 3px rgba(0,0,0,.8)!important}',
    '.gx-small{text-align:right!important;text-wrap:balance!important;font-size:14px!important;font-weight:700!important;color:#ffffff!important;-webkit-text-fill-color:#ffffff!important;margin:12px 0 0!important;line-height:1.85!important;max-width:none!important;text-shadow:0 3px 14px rgba(0,0,0,.95),0 1px 3px rgba(0,0,0,.85)!important}',
    '.gx-btns{display:flex!important;gap:10px!important;margin:18px 0 0!important;width:100%!important}',
    '.gx-btns a{flex:1 1 0!important;min-width:0!important;height:58px!important;border-radius:16px!important;display:inline-flex!important;align-items:center!important;justify-content:center!important;gap:8px!important;font-size:14.5px!important;font-weight:900!important;color:#fff!important;-webkit-text-fill-color:#fff!important;border:0!important;text-shadow:0 1px 3px rgba(0,0,0,.3)!important;box-shadow:0 12px 24px -14px rgba(0,0,0,.9)!important}',
    '.gx-b-or{background:#F5720B!important;background-image:linear-gradient(180deg,#FB811E 0%,#F5720B 55%,#E05F00 100%)!important;box-shadow:0 14px 30px -10px rgba(245,114,11,.85),0 2px 0 rgba(255,255,255,.18) inset!important}',
    '.gx-b-gr{background:#1E7A40!important;background-image:linear-gradient(180deg,#2E9E58 0%,#1E7A40 55%,#14602F 100%)!important}',
    '.gx-mark{width:.92em!important;height:.92em!important;display:inline-block!important;vertical-align:-.08em!important;margin-inline-start:.22em!important;object-fit:contain!important}',
    '.gx-b-gl{background:rgba(255,255,255,.14)!important;background-image:none!important;border:1.5px solid rgba(255,255,255,.55)!important;backdrop-filter:blur(10px) saturate(1.1)!important;-webkit-backdrop-filter:blur(10px) saturate(1.1)!important;box-shadow:none!important}',
    '.gx-btns a svg{width:18px!important;height:18px!important;flex:0 0 auto!important;stroke:#fff!important;fill:none!important;stroke-width:2.2!important}',
    '.gx-search{display:flex!important;align-items:center!important;gap:8px!important;margin:12px 0 0!important;width:100%!important;height:54px!important;border-radius:999px!important;padding:6px 6px 6px 6px!important;background:rgba(255,255,255,.14)!important;border:1.5px solid rgba(255,255,255,.42)!important;box-shadow:none!important;backdrop-filter:blur(14px) saturate(1.15)!important;-webkit-backdrop-filter:blur(14px) saturate(1.15)!important;box-sizing:border-box!important}',
    '.gx-search input{flex:1 1 auto!important;min-width:0!important;background:transparent!important;background-color:transparent!important;border:0!important;border-radius:0!important;box-shadow:none!important;outline:none!important;color:#fff!important;font-family:inherit!important;font-size:12.5px!important;font-weight:700!important;padding:0 12px!important;text-align:right!important;appearance:none!important;-webkit-appearance:none!important;-webkit-text-fill-color:#fff!important}',
    '.gx-search input::placeholder{color:rgba(255,255,255,.88)!important;opacity:1!important}',
    '.gx-sbtn{height:42px!important;padding:0 18px!important;border-radius:999px!important;background:#F5720B!important;color:#fff!important;-webkit-text-fill-color:#fff!important;border:0!important;font-family:inherit!important;font-weight:900!important;font-size:13.5px!important;flex:0 0 auto!important;cursor:pointer!important}',
    '.gx-mag{width:20px!important;height:20px!important;flex:0 0 auto!important;stroke:#fff!important;fill:none!important;stroke-width:2!important}',
    '.gx-chips{display:flex!important;flex-wrap:wrap!important;gap:6px!important;overflow:visible!important;margin:12px 0 0!important;width:100%!important;padding-bottom:0!important;justify-content:flex-start!important}',
    '.gx-chips::-webkit-scrollbar{display:none!important}',
    '.gx-chips a{flex:0 0 auto!important;font-size:11px!important;font-weight:800!important;color:#fff!important;-webkit-text-fill-color:#fff!important;background:rgba(255,255,255,.16)!important;border:1px solid rgba(255,255,255,.36)!important;border-radius:999px!important;padding:7px 9px!important;text-decoration:none!important;text-shadow:0 1px 4px rgba(0,0,0,.6)!important}',
    '.gx-chips a.gx-more{background:rgba(245,114,11,.92)!important;border-color:rgba(255,138,31,.95)!important;font-weight:900!important}',
    '.gx-proof{display:flex!important;align-items:center!important;gap:10px!important;margin:16px 0 0!important;padding-right:0!important;text-align:right!important}',
    '.gx-avs{display:flex!important;align-items:center!important}',
    '.gx-av{width:34px!important;height:34px!important;border-radius:50%!important;background:rgba(255,255,255,.2)!important;border:1.5px solid rgba(255,255,255,.6)!important;display:flex!important;align-items:center!important;justify-content:center!important;margin-inline-start:-10px!important;backdrop-filter:blur(8px)!important}',
    '.gx-av:first-child{margin-inline-start:0!important}',
    '.gx-av svg{width:17px!important;height:17px!important;stroke:#fff!important;fill:none!important;stroke-width:2!important}',
    '.gx-pt{font-size:13px!important;font-weight:900!important;color:#fff!important;-webkit-text-fill-color:#fff!important;line-height:1.3!important;text-shadow:0 1px 5px rgba(0,0,0,.7)!important}',
    '.gx-num{display:block!important;color:#F5720B!important;-webkit-text-fill-color:#F5720B!important;font-size:19px!important;font-weight:900!important;line-height:1.25!important;margin-top:2px!important;text-shadow:0 2px 8px rgba(0,0,0,.6)!important}',
    '.gx-stars{display:block!important;color:#FFB020!important;-webkit-text-fill-color:#FFB020!important;font-size:14px!important;letter-spacing:3px!important;margin-top:2px!important}'
  ].join('');

  function gxSvg(paths, cls, box) {
    var ns = 'http://www.w3.org/2000/svg';
    var s2 = document.createElementNS(ns, 'svg');
    s2.setAttribute('viewBox', box || '0 0 24 24');
    if (cls) s2.setAttribute('class', cls);
    s2.setAttribute('aria-hidden', 'true');
    for (var i = 0; i < paths.length; i++) {
      var pa = document.createElementNS(ns, 'path');
      pa.setAttribute('d', paths[i]);
      s2.appendChild(pa);
    }
    return s2;
  }

  function heroFix() {
    try {
      var box = document.querySelector('.gx-hero');
      if (!box) return;
      var sec = document.querySelector('.hero');
      if (sec) {
        var pg = 'rgb(11,31,22)';
        try {
          var bb2 = getComputedStyle(document.body).backgroundColor || '';
          if (/^rgba?\(/.test(bb2) && bb2.indexOf('0, 0, 0, 0') < 0) pg = bb2.replace(/rgba?\(([^)]+)\)/, function (m, g) { return 'rgb(' + g.split(',').slice(0, 3).join(',') + ')'; });
        } catch (e2) {}
        var topCol = 'rgb(37,67,35)';
        var botCol = 'rgb(10,38,17)';
        var fadeTop = 'linear-gradient(180deg,' + topCol + ' 0px,rgba(37,67,35,.9) 12px,rgba(37,67,35,.42) 30px,rgba(255,255,255,0) 56px)';
        var fadeBot = 'linear-gradient(0deg,' + botCol + ' 0px,rgba(10,38,17,.74) 52px,rgba(10,38,17,.36) 122px,rgba(255,255,255,0) 212px)';
        sec.style.setProperty('background-image', fadeTop + ',' + fadeBot + ',linear-gradient(180deg,rgba(6,18,12,.42) 0%,rgba(6,18,12,.18) 30%,rgba(6,18,12,.14) 55%,rgba(6,18,12,.26) 78%,rgba(6,18,12,.50) 100%),' + 'url(' + ((gxHeroFor(location.pathname.replace(/\/+$/, '')) || GX_HERO_HOME).bg) + ')', 'important');
        sec.style.setProperty('background-size', 'cover', 'important');
        sec.style.setProperty('background-position', ((gxHeroFor(location.pathname.replace(/\/+$/, '')) || GX_HERO_HOME).bgPos), 'important');
        sec.style.setProperty('min-height', 'auto', 'important');
        sec.style.setProperty('height', 'auto', 'important');
        sec.style.setProperty('padding-top', '0', 'important');
        sec.style.setProperty('padding-bottom', '0', 'important');
        sec.style.setProperty('overflow', 'hidden', 'important');
        try {
          var hb = document.querySelector('.hd-search, header .search, .top-search, header');
          var hbr = hb ? hb.getBoundingClientRect().bottom : 0;
          var st2 = sec.getBoundingClientRect().top + (window.pageYOffset || 0);
          var pull = Math.round(st2 - hbr);
          if (pull > 0 && pull < 90) sec.style.setProperty('margin-top', '-' + pull + 'px', 'important');
        } catch (e3) {}
        sec.style.setProperty('background-repeat', 'no-repeat', 'important');
        sec.style.setProperty('box-shadow', 'none', 'important');
        sec.style.setProperty('display', 'flex', 'important');
        sec.style.setProperty('align-items', 'center', 'important');
        sec.style.setProperty('margin-left', '0', 'important');
        sec.style.setProperty('margin-right', '0', 'important');
        sec.style.setProperty('margin-top', '0', 'important');
        sec.style.setProperty('border-radius', '0', 'important');
        sec.style.setProperty('width', '100%', 'important');
        sec.style.setProperty('max-width', 'none', 'important');
      }
      box.style.setProperty('background', 'transparent', 'important');
      box.style.setProperty('border', '0', 'important');
      box.style.setProperty('border-radius', '0', 'important');
      box.style.setProperty('box-shadow', 'none', 'important');
      box.style.setProperty('backdrop-filter', 'none', 'important');
      box.style.setProperty('-webkit-backdrop-filter', 'none', 'important');
      var shiftR = {'.gx-pill': '-30px', '.gx-h1': '-30px', '.gx-sub': '-30px', '.gx-small': '-30px', '.gx-btns': '-30px', '.gx-search': '-30px', '.gx-chips': '-30px', '.gx-proof': '-30px'};
      for (var sk in shiftR) {
        if (!shiftR.hasOwnProperty(sk)) continue;
        var sn = box.querySelectorAll(sk);
        for (var sj = 0; sj < sn.length; sj++) sn[sj].style.setProperty('margin-right', shiftR[sk], 'important');
      }
      /* داخل cp-inner (صفحة المكتبة) الإزاحة السالبة بتطلّع المحتوى برّه الكارت وبتعمل فايض أفقي ١٤px — نلغيها هناك */
      if (box.closest && box.closest('.cp-inner')) {
        for (var sk3 in shiftR) {
          if (!shiftR.hasOwnProperty(sk3)) continue;
          var sn3 = box.querySelectorAll(sk3);
          for (var sj3 = 0; sj3 < sn3.length; sj3++) sn3[sj3].style.setProperty('margin-right', '0px', 'important');
        }
      }
      var ra = ['.gx-pill', '.gx-h1', '.gx-l1', '.gx-l2', '.gx-sub', '.gx-small', '.gx-pt', '.gx-num', '.gx-stars'];
      for (var qi = 0; qi < ra.length; qi++) {
        var qn = box.querySelectorAll(ra[qi]);
        for (var qj = 0; qj < qn.length; qj++) qn[qj].style.setProperty('text-align', 'right', 'important');
      }
      var guard = ['.gx-pill', '.gx-h1', '.gx-sub', '.gx-small', '.gx-proof'];
      for (var gi = 0; gi < guard.length; gi++) {
        var gn = box.querySelectorAll(guard[gi]);
        for (var gj = 0; gj < gn.length; gj++) {
          gn[gj].style.setProperty('max-width', 'calc(100% - 6px)', 'important');
          gn[gj].style.setProperty('box-sizing', 'border-box', 'important');
        }
      }
      var txtEl = box.parentNode;
      if (txtEl) {
        for (var ci = 0; ci < txtEl.children.length; ci++) {
          var ch = txtEl.children[ci];
          if (ch !== box) ch.style.setProperty('display', 'none', 'important');
        }
      }
      var ph = document.querySelector('.hero .hero-ph');
      if (ph) ph.style.setProperty('display', 'none', 'important');
      if (txtEl) {
        txtEl.style.setProperty('background', 'transparent', 'important');
        txtEl.style.setProperty('background-image', 'none', 'important');
        txtEl.style.setProperty('border', '0', 'important');
        txtEl.style.setProperty('border-radius', '0', 'important');
        txtEl.style.setProperty('box-shadow', 'none', 'important');
        txtEl.style.setProperty('backdrop-filter', 'none', 'important');
        txtEl.style.setProperty('-webkit-backdrop-filter', 'none', 'important');
        txtEl.style.setProperty('padding-left', '20px', 'important');
        txtEl.style.setProperty('padding-right', '20px', 'important');
        txtEl.style.setProperty('margin-left', '0', 'important');
        txtEl.style.setProperty('margin-right', '0', 'important');
        txtEl.style.setProperty('width', '100%', 'important');
        txtEl.style.setProperty('max-width', 'none', 'important');
        txtEl.style.setProperty('box-sizing', 'border-box', 'important');
      }
      var l1 = box.querySelector('.gx-l1'), l2 = box.querySelector('.gx-l2');
      if (l1) { l1.style.setProperty('color', '#fff', 'important'); l1.style.setProperty('-webkit-text-fill-color', '#fff', 'important'); }
      if (l2) { l2.style.setProperty('color', '#5FD24A', 'important'); l2.style.setProperty('-webkit-text-fill-color', '#5FD24A', 'important'); }
      var sub = box.querySelector('.gx-sub');
      if (sub) { sub.style.setProperty('color', '#fff', 'important'); sub.style.setProperty('-webkit-text-fill-color', '#fff', 'important'); }
      var sb = box.querySelector('.gx-sub b');
      if (sb) { sb.style.setProperty('color', '#F5720B', 'important'); sb.style.setProperty('-webkit-text-fill-color', '#F5720B', 'important'); }
      var orr = box.querySelector('.gx-b-or');
      if (orr) {
        orr.style.setProperty('background', '#F5720B', 'important');
        orr.style.setProperty('background-image', 'linear-gradient(180deg,#FB811E 0%,#F5720B 55%,#E05F00 100%)', 'important');
        orr.style.setProperty('backdrop-filter', 'none', 'important');
        orr.style.setProperty('-webkit-backdrop-filter', 'none', 'important');
        orr.style.setProperty('border', '0', 'important');
      }
      var num = box.querySelector('.gx-num');
      if (num) { num.style.setProperty('color', '#F5720B', 'important'); num.style.setProperty('-webkit-text-fill-color', '#F5720B', 'important'); }
      var st = box.querySelector('.gx-stars');
      if (st) { st.style.setProperty('color', '#FFB020', 'important'); st.style.setProperty('-webkit-text-fill-color', '#FFB020', 'important'); }
      var pt = box.querySelector('.gx-pt');
      if (pt) { pt.style.setProperty('color', '#fff', 'important'); pt.style.setProperty('-webkit-text-fill-color', '#fff', 'important'); }
      var sm = box.querySelector('.gx-small');
      if (sm) { sm.style.setProperty('color', '#eef6f0', 'important'); sm.style.setProperty('-webkit-text-fill-color', '#eef6f0', 'important'); }
    } catch (e) {}
  }

  try {
    if (!window.__gxHeroPulse) {
      window.__gxHeroPulse = setInterval(function () {
        try { if (document.visibilityState !== 'hidden') heroFix(); } catch (e) {}
      }, 350);
      setTimeout(function () { try { clearInterval(window.__gxHeroPulse); } catch (e) {} window.__gxHeroPulse = null; }, 120000);
    }
  } catch (e) {}

  var GX_HERO_HOME = {
    bg: '/images/heroes-sec/library-1200.webp',
    bgPos: '50% 42%',
    pill: 'مكتبة معرفية متكاملة',
    l1: 'المكتبة',
    l2: 'الزراعية',
    sub: 'معرفة موثوقة… ',
    subB: 'لزراعة أنجح',
    small: 'مقالات وأدلة عملية وأبحاث محدثة من خبراء الزراعة، تساعدك على اتخاذ قرارات أدق في كل مرحلة من مراحل محصولك.',
    btn1: { t: 'الأدلة الإرشادية', h: '/books' },
    btn2: { t: 'تصفح المقالات', h: '/articles' },
    search: { action: '/search', ph: 'ابحث عن مقال أو آفة...', btn: 'بحث' },
    chips: [
      ['شتلات', '/crops'],
      ['دودة ورق القطن', '/disease-cotton-cotton-leafworm'],
      ['الري بالتقطير', '/irrigation'],
      ['تسميد القطن', '/fert'],
      ['العنكبوت الأحمر', '/disease-peach-spider-mite'],
      ['المزيد', '/amrad']
    ],
    proof: { pre: 'يثق بمحتوى المكتبة أكثر من', num: '12,000+ مزارع' }
  };
  function gxHeroFor(path) {
    try {
      var pages = window.GX_HERO_PAGES || {};
      if (pages[path]) {
        var base = {}, k;
        for (k in GX_HERO_HOME) base[k] = GX_HERO_HOME[k];
        for (k in pages[path]) base[k] = pages[path][k];
        return base;
      }
      if (path === '') return null; /* الرئيسية: سيب الهيرو الأصلي زي ما هو — هيرو المكتبة لصفحة المكتبة بس */
      if (path === '/library-pro') { var b2 = {}, k2; for (k2 in GX_HERO_HOME) b2[k2] = GX_HERO_HOME[k2]; return b2; }
    } catch (e) {}
    return null;
  }
  function heroType() {
    try {
      var path = location.pathname.replace(/\/+$/, '');
      var cfg = gxHeroFor(path);
      if (!cfg) return;
      var txt = document.querySelector('.hero .hero-txt') || document.querySelector('.cp-hero .cp-inner');
      var isCp = !!(txt && txt.className && txt.className.indexOf('cp-inner') > -1);
      if (!txt || txt.querySelector('.gx-hero')) return;
      if (!document.getElementById('gx-hero-css')) {
        var st = document.createElement('style');
        st.id = 'gx-hero-css';
        st.textContent = GX_HERO_CSS;
        document.head.appendChild(st);
      }
      var box = document.createElement('div');
      box.className = 'gx-hero';

      var pill = document.createElement('span');
      pill.className = 'gx-pill';
      pill.appendChild(gxSvg(['M4 5.5A2.5 2.5 0 0 1 6.5 3H19v15.5H6.5A2.5 2.5 0 0 0 4 21z', 'M8 7h7M8 10.5h5'], '', '0 0 24 24'));
      pill.appendChild(document.createTextNode(cfg.pill));
      box.appendChild(pill);

      var h1 = document.createElement('h1');
      h1.className = 'gx-h1';
      var l1 = document.createElement('span');
      l1.className = 'gx-l1';
      l1.textContent = cfg.l1;
      var l2 = document.createElement('span');
      l2.className = 'gx-l2';
      l2.textContent = cfg.l2;
      h1.appendChild(l1);
      h1.appendChild(l2);
      box.appendChild(h1);

      var curve = gxSvg(['M6 18C70 6 170 5 294 13'], 'gx-curve', '0 0 300 24');
      curve.setAttribute('stroke', '#5FBF3E');
      curve.setAttribute('fill', 'none');
      curve.setAttribute('stroke-width', '5');
      curve.setAttribute('stroke-linecap', 'round');
      box.appendChild(curve);

      var sub = document.createElement('p');
      sub.className = 'gx-sub';
      sub.appendChild(document.createTextNode(cfg.sub));
      var bb = document.createElement('b');
      bb.textContent = cfg.subB;
      sub.appendChild(bb);
      box.appendChild(sub);

      var small = document.createElement('p');
      small.className = 'gx-small';
      small.textContent = cfg.small;
      box.appendChild(small);

      var btns = document.createElement('div');
      btns.className = 'gx-btns';
      var bg = document.createElement('a');
      bg.className = 'gx-b-gl';
      bg.href = cfg.btn1.h;
      bg.appendChild(gxSvg(['M4 5.5A2.5 2.5 0 0 1 6.5 3H19v15.5H6.5A2.5 2.5 0 0 0 4 21z', 'M8 7h7M8 10.5h5']));
      bg.appendChild(document.createTextNode(cfg.btn1.t));
      var bo = document.createElement('a');
      bo.className = 'gx-b-or';
      bo.href = cfg.btn2.h;
      bo.appendChild(document.createTextNode(cfg.btn2.t));
      bo.appendChild(gxSvg(['M19 12H5', 'm11 6-6 6 6 6']));
      btns.appendChild(bg);
      btns.appendChild(bo);
      box.appendChild(btns);

      var form = document.createElement('form');
      form.className = 'gx-search';
      form.setAttribute('action', cfg.search.action);
      form.setAttribute('method', 'get');
      var btn = document.createElement('button');
      btn.className = 'gx-sbtn';
      btn.type = 'submit';
      btn.textContent = cfg.search.btn;
      var inp = document.createElement('input');
      inp.type = 'search';
      inp.name = 'q';
      inp.setAttribute('placeholder', cfg.search.ph);
      inp.style.setProperty('background', 'transparent', 'important');
      inp.style.setProperty('background-color', 'transparent', 'important');
      inp.style.setProperty('border', '0', 'important');
      inp.style.setProperty('border-radius', '0', 'important');
      inp.style.setProperty('box-shadow', 'none', 'important');
      inp.style.setProperty('font-size', '12.5px', 'important');
      inp.style.setProperty('text-align', 'right', 'important');
      form.appendChild(gxSvg(['M11 4a7 7 0 1 0 0 14 7 7 0 0 0 0-14Z', 'M20 20l-3.6-3.6'], 'gx-mag'));
      form.appendChild(inp);
      form.appendChild(btn);
      box.appendChild(form);

      var chips = document.createElement('div');
      chips.className = 'gx-chips';
      var terms = cfg.chips || [
        ['شتلات', '/crops'],
        ['دودة ورق القطن', '/disease-cotton-cotton-leafworm'],
        ['الري بالتقطير', '/irrigation'],
        ['تسميد القطن', '/fert'],
        ['العنكبوت الأحمر', '/disease-peach-spider-mite'],
        ['المزيد', '/amrad']
      ];
      for (var i = 0; i < terms.length; i++) {
        var a = document.createElement('a');
        a.href = terms[i][1];
        a.textContent = terms[i][0];
        if (terms[i][0] === 'المزيد') a.className = 'gx-more';
        chips.appendChild(a);
      }
      box.appendChild(chips);

      var proof = document.createElement('div');
      proof.className = 'gx-proof';
      var pt = document.createElement('div');
      pt.className = 'gx-pt';
      pt.appendChild(document.createTextNode(cfg.proof.pre));
      var num = document.createElement('b');
      num.className = 'gx-num';
      num.textContent = cfg.proof.num;
      pt.appendChild(num);
      var stars = document.createElement('span');
      stars.className = 'gx-stars';
      stars.textContent = '★★★★★';
      pt.appendChild(stars);
      proof.appendChild(pt);
      box.appendChild(proof);

      var km = document.querySelector('.hero-in > .kmark');
      if (km) km.style.setProperty('display', 'none', 'important');
      var olds = txt.querySelectorAll(':scope > .pill, :scope > .lead');
      for (var q = 0; q < olds.length; q++) olds[q].style.setProperty('display', 'none', 'important');
      var oldH1 = txt.querySelector(':scope > h1');
      if (oldH1) oldH1.style.setProperty('display', 'none', 'important');
      h1.style.setProperty('font-size', 'clamp(40px,13.4vw,66px)', 'important');
      h1.style.setProperty('line-height', '1', 'important');
      h1.style.setProperty('font-weight', '900', 'important');
      h1.style.setProperty('letter-spacing', '-1.2px', 'important');
      h1.style.setProperty('color', '#fff', 'important');
      h1.style.setProperty('-webkit-text-fill-color', '#fff', 'important');
      h1.style.setProperty('text-shadow', '0 3px 16px rgba(0,0,0,.5)', 'important');
      h1.style.setProperty('margin', '12px 0 0', 'important');
      l1.style.setProperty('display', 'block', 'important');
      l1.style.setProperty('color', '#fff', 'important');
      l1.style.setProperty('-webkit-text-fill-color', '#fff', 'important');
      l2.style.setProperty('display', 'block', 'important');
      l2.style.setProperty('font-style', 'normal', 'important');
      l2.style.setProperty('font-size', '1.04em', 'important');
      l2.style.setProperty('line-height', '1.02', 'important');
      l2.style.setProperty('margin-top', '2px', 'important');
      l2.style.setProperty('color', '#5FD24A', 'important');
      l2.style.setProperty('-webkit-text-fill-color', '#5FD24A', 'important');
      l2.style.setProperty('text-shadow', '0 3px 16px rgba(0,0,0,.5)', 'important');
      box.style.setProperty('background', 'rgba(255,255,255,.06)', 'important');
      box.style.setProperty('border', '1.5px solid rgba(255,255,255,.42)', 'important');
      box.style.setProperty('border-radius', '22px', 'important');
      box.style.setProperty('padding', '18px 16px 20px', 'important');
      box.style.setProperty('backdrop-filter', 'blur(4px) saturate(1.15)', 'important');
      box.style.setProperty('-webkit-backdrop-filter', 'blur(4px) saturate(1.15)', 'important');
      box.style.setProperty('box-shadow', '0 18px 40px -26px rgba(0,0,0,.9), inset 0 1px 0 rgba(255,255,255,.45)', 'important');
      if (isCp) {
        /* خانة البحث بتفضل ظاهرة في الهيرو (زي الموك-أب اللي كريم وافقه) */
        var olds2 = txt.querySelectorAll(':scope > .cp-eyebrow, :scope > h1, :scope > p');
        for (var q2 = 0; q2 < olds2.length; q2++) olds2[q2].style.setProperty('display', 'none', 'important');
        var cpH = document.querySelector('.cp-hero');
        if (cpH) {
          var fT = 'linear-gradient(180deg,rgb(37,67,35) 0px,rgba(37,67,35,.9) 12px,rgba(37,67,35,.42) 30px,rgba(255,255,255,0) 56px)';
          var fB = 'linear-gradient(0deg,rgb(10,38,17) 0px,rgba(10,38,17,.74) 52px,rgba(10,38,17,.36) 122px,rgba(255,255,255,0) 212px)';
          cpH.style.setProperty('background-image', fT + ',' + fB + ',linear-gradient(180deg,rgba(6,18,12,.42) 0%,rgba(6,18,12,.18) 30%,rgba(6,18,12,.14) 55%,rgba(6,18,12,.26) 78%,rgba(6,18,12,.50) 100%),url(' + GX_HERO_HOME.bg + ')', 'important');
          cpH.style.setProperty('background-size', 'cover', 'important');
          cpH.style.setProperty('background-position', GX_HERO_HOME.bgPos, 'important');
          cpH.style.setProperty('background-color', 'rgb(11,31,22)', 'important');
        }
      }
      txt.insertBefore(box, txt.firstChild);
    } catch (e) {}
  }


  function gharsaBrandLogo() {
    try {
      var ims = document.querySelectorAll('.hg-lm, header .hg-lm, .hg-bar img.hg-lm');
      for (var i = 0; i < ims.length; i++) {
        var im = ims[i];
        if (im.getAttribute('data-gharsa') === '1') continue;
        im.setAttribute('data-gharsa', '1');
        im.src = '/images/brand/gharsa-logo-h.jpg?v=1';
        im.style.setProperty('height', '52px', 'important');
        im.style.setProperty('width', 'auto', 'important');
        im.style.setProperty('max-width', 'none', 'important');
        im.style.setProperty('max-height', 'none', 'important');
        im.style.setProperty('aspect-ratio', 'auto', 'important');
        im.style.setProperty('border-radius', '8px', 'important');
        im.style.setProperty('object-fit', 'contain', 'important');
        im.style.setProperty('box-shadow', '0 6px 16px -10px rgba(0,0,0,.8)', 'important');
      }
    } catch (e) {}
  }

  function fixImgs() {
    var list = document.images;
    for (var i = 0; i < list.length; i++) {
      var im = list[i];
      if (im.closest && im.closest('.shell-top,.hg-bar,.hg-band,header,.km-logo,.hg-lm')) continue;
      var s0 = im.getAttribute('src') || '';
      if (/^images\//.test(s0)) { im.setAttribute('src', '/' + s0); continue; }
      if (im.complete && !im.naturalWidth) {
        var u = im.currentSrc || im.src || '';
        var m = u.match(/\/images\/.*$/);
        if (m) {
          var alt = location.origin + m[0];
          if (u !== alt) im.setAttribute('src', alt);
        }
      }
    }
  }
  function booksTint() {
    if (!/^\/books/.test(location.pathname)) return;
    document.documentElement.classList.add('gx-books');
    var ps0 = document.querySelector('.fx-ps');
    if (ps0 && !ps0.getAttribute('data-gxtint')) {
      ps0.setAttribute('data-gxtint', '1');
      ps0.style.setProperty('filter', 'grayscale(1) brightness(.86) sepia(.95) hue-rotate(88deg) saturate(2.6)', 'important');
    }
    if (document.getElementById('gx-books-tint')) return;
    var st = document.createElement('style');
    st.id = 'gx-books-tint';
    st.textContent = 'html.gx-books .fx-ps,html.gx-books .fx-ps>div,html.gx-books .fx-ps img,html.gx-books .fx-bg,html.gx-books .fx-bg img,html.gx-books .bk-bg img{filter:grayscale(1) brightness(.86) sepia(.95) hue-rotate(88deg) saturate(2.6)!important}';
    (document.head || document.documentElement).appendChild(st);
  }



  function bgLayer() {
    var photo = '';
    var gx = document.getElementById('gx-bg');
    if (gx) {
      var m = (getComputedStyle(gx).backgroundImage || '').match(/url\(["']?([^"')]+)["']?\)/);
      if (m) photo = m[1];
    }
    if (!photo) {
      var sels = ['.sv-bg img', '.bk-bg img', '.am-bg img', '.fx-bg img', '.aghero img', '.ph-hero img', '.hero img', '.hero-bg img'];
      for (var i = 0; i < sels.length && !photo; i++) {
        var e = document.querySelector(sels[i]);
        if (e && (e.currentSrc || e.src)) photo = e.currentSrc || e.src;
      }
    }
    if (!photo) {
      var fb = document.querySelector('.fx-bg');
      if (fb) {
        var m2 = (getComputedStyle(fb).backgroundImage || '').match(/url\(["']?([^"')]+)["']?\)/);
        if (m2) photo = m2[1];
      }
    }
    if (!photo) return '';
    var bg = document.getElementById('gx-bg');
    if (!bg) {
      bg = document.createElement('div');
      bg.id = 'gx-bg';
      bg.setAttribute('aria-hidden', 'true');
      if (document.body.firstChild) document.body.insertBefore(bg, document.body.firstChild);
      else document.body.appendChild(bg);
    }
    __layerStyle = bg.style;
    bg.style.cssText = 'position:fixed!important;inset:0!important;width:100%!important;height:100%!important;z-index:0!important;pointer-events:none!important;display:block!important;filter:none!important;transform:none!important;';
    var sc0 = /^\/books/.test(location.pathname) ? '8,74,46' : '4,20,14';
    bg.style.setProperty('background', 'linear-gradient(180deg,rgba(' + sc0 + ',.40) 0%,rgba(' + sc0 + ',.48) 45%,rgba(' + sc0 + ',.56) 100%),url("' + photo + '") center/cover no-repeat', 'important');
    var warmPg = /^\/books/.test(location.pathname);
    if (warmPg) {
      bg.style.setProperty('filter', 'grayscale(1) brightness(.86) sepia(.95) hue-rotate(88deg) saturate(2.6)', 'important');
      bg.style.setProperty('background-blend-mode', 'multiply, normal', 'important');
    }
    try {
      var probe = new Image();
      probe.onload = function () {
        try {
          var cv = document.createElement('canvas');
          cv.width = 8; cv.height = 8;
          var cx = cv.getContext('2d');
          cx.drawImage(probe, 0, 0, 8, 8);
          var d = cx.getImageData(0, 0, 8, 8).data, sum = 0, n = 0;
          for (var q = 0; q < d.length; q += 4) { sum += (0.299 * d[q] + 0.587 * d[q + 1] + 0.114 * d[q + 2]) / 255; n++; }
          var lum = sum / n;
          var dark = lum < 0.42;
          var sc = dark ? [0.34, 0.40, 0.46] : [0.48, 0.55, 0.62];
          var veil = dark ? 'linear-gradient(0deg,rgba(255,255,255,.07),rgba(255,255,255,.03)),' : '';
          var base = /^\/books/.test(location.pathname) ? '8,74,46' : '4,20,14';
          bg.style.setProperty('background', veil + 'linear-gradient(180deg,rgba(' + base + ',' + sc[0] + ') 0%,rgba(' + base + ',' + sc[1] + ') 45%,rgba(' + base + ',' + sc[2] + ') 100%),url("' + photo + '") center/cover no-repeat', 'important');
        } catch (e) {}
      };
      probe.src = photo;
    } catch (e) {}
    return photo;
  }

  function darkPass() {
    var els = document.querySelectorAll('body *');
    var lim = Math.min(els.length, 25000);
    var n = 0;
    for (var i = 0; i < lim; i++) {
      var e = els[i];
      if (/^(HTML|BODY|SCRIPT|STYLE|SVG|PATH|IMG|VIDEO|IFRAME|CANVAS|INPUT|TEXTAREA|SELECT|OPTION)$/.test(e.tagName)) continue;
      if (e.id === 'gx-green2' || e.id === 'gx-bg') continue;
      if (e.parentNode && e.parentNode.classList && e.parentNode.classList.contains('car-track')) continue;
      var cn = String(e.className && e.className.baseVal !== undefined ? e.className.baseVal : (e.className || ''));
      if (/gx-bg|gx-green2|veil|scrim|overlay|shade|fx-bg|bk-bg|am-bg|sv-bg|fx-photo|bg-layer|car-arrow|car-more|car-pager|car-dots/.test(cn)) continue;
      var cs = getComputedStyle(e);
      var bgi = cs.backgroundImage || '';
      var bc = cs.backgroundColor || '';
      if ((!bgi || bgi === 'none') && (!bc || bc === 'rgba(0, 0, 0, 0)' || bc === 'transparent')) continue;
      var am = bc.match(/rgba\(\s*\d+,\s*\d+,\s*\d+,\s*([\d.]+)\)/);
      var bcAlpha = am ? parseFloat(am[1]) : (bc && bc !== 'rgba(0, 0, 0, 0)' && bc !== 'transparent' ? 1 : 0);
      var isGrad = /gradient/.test(bgi);
      var alpha = isGrad ? 1 : bcAlpha;
      if (alpha < 0.20) continue;
      var wm = !isGrad && bc.match(/^rgba\(255,\s*255,\s*255,\s*([\d.]+)\)$/);
      if (wm) {
        if (parseFloat(wm[1]) < 0.16) {
          e.style.setProperty('background', 'rgba(255,255,255,.16)', 'important');
          e.style.setProperty('-webkit-backdrop-filter', 'blur(12px) saturate(1.2)', 'important');
          e.style.setProperty('backdrop-filter', 'blur(12px) saturate(1.2)', 'important');
          n++;
        }
        continue;
      }
      if (e.closest && e.closest('.gx-hero')) continue;
      var lum = lumOf(/gradient/.test(bgi) ? bgi : bc);
      if (lum < 0) continue;
      var dark = alpha > 0.40 && lum < 0.46;
      var white = alpha > 0.72 && lum > 0.86;
      if (!dark && !white) continue;
      e.style.setProperty('background', 'linear-gradient(180deg,rgba(255,255,255,.18),rgba(255,255,255,.07))', 'important');
      e.style.setProperty('-webkit-backdrop-filter', 'blur(11px) saturate(1.2)', 'important');
      e.style.setProperty('backdrop-filter', 'blur(11px) saturate(1.2)', 'important');
      e.style.setProperty('border-color', 'rgba(255,255,255,.32)', 'important');
      e.style.setProperty('box-shadow', '0 10px 24px -20px rgba(0,0,0,.7)', 'important');
      n++;
    }
    return n;
  }

  function textPass() {
    var els = document.querySelectorAll('body *');
    var lim = Math.min(els.length, 25000);
    var n = 0;
    for (var i = 0; i < lim; i++) {
      var e = els[i];
      if (/^(SCRIPT|STYLE|SVG|PATH|IMG|VIDEO|IFRAME|CANVAS|INPUT|TEXTAREA|SELECT|OPTION)$/.test(e.tagName)) continue;
      var own = false;
      for (var c = e.firstChild; c; c = c.nextSibling) { if (c.nodeType === 3 && (c.nodeValue || '').trim()) { own = true; break; } }
      if (!own) continue;
      if (e.closest && e.closest('.gx-hero')) continue;
      var cs = getComputedStyle(e);
      var f = (cs.webkitTextFillColor && cs.webkitTextFillColor !== 'rgb(0, 0, 0)') ? cs.webkitTextFillColor : cs.color;
      var l = lumOf(f);
      if (l < 0 || l > 0.52) continue;
      var head = /^(H1|H2|H3|H4|H5|B|STRONG|EM|U)$/.test(e.tagName) || parseFloat(cs.fontWeight) >= 700;
      var col = head ? '#ffffff' : '#e6f2ea';
      e.style.setProperty('color', col, 'important');
      e.style.setProperty('-webkit-text-fill-color', col, 'important');
      e.style.setProperty('text-shadow', '0 1px 2px rgba(0,0,0,.92),0 2px 7px rgba(0,0,0,.72)', 'important');
      n++;
    }
    return n;
  }

  function unify() {
    try { patchSetProp(); unifyCSS(); bgLayer(); darkPass(); textPass(); } catch (e) {}
  }

  function run() {
    noStats();
    glassAll();
    refCard();
    scrimPass();
    bigIcons();
    gharsa();
    injectCSS();
    var idx = 0, done = [];
    MAP.forEach(function (pair) {
      var hosts = document.querySelectorAll(pair[0]);
      Array.prototype.forEach.call(hosts, function (track) {
        if (track.classList.contains('car-track') || track.hasAttribute('data-carall')) return;
        if (track.hasAttribute('data-car')) {
          try {
            var dk = track.getAttribute('data-car');
            var op = document.querySelector('.car-pager[data-pager="' + dk + '"]');
            if (op && op.parentNode) op.parentNode.removeChild(op);
          } catch (e0) {}
          track.removeAttribute('data-car');
        }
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
    gharsaBrandLogo();unify();fixImgs();svgCap();heroType();heroFix();booksTint();
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', run);
  else run();
  window.addEventListener('load', function () { run(); gharsaBrandLogo(); scrimPass(); glassPass(); glassAll(); refCard(); unify();fixImgs();svgCap();heroType();heroFix();booksTint(); });
  var __t = 0, __tmr = setInterval(function () { run(); glassPass(); glassAll(); refCard(); unify();fixImgs();svgCap();heroType();heroFix();booksTint(); if (++__t > 40) clearInterval(__tmr); }, 1100);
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
