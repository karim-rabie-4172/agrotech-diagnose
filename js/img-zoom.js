/* اجرو تيك — تكبير الصور: lightbox بزوم باللمس والماوس، وإغلاق بس.
   بيشتغل لوحده على أي صورة جوّه <figure> أو جوّه عنصر عليه data-zoom.
   للتعطيل على صورة: data-nozoom. */
(function () {
  'use strict';
  if (window.AGZoom) return;

  var MIN_W = 90;            /* الصور الأصغر من كده (أيقونات) مش بتتكبر */
  var MAX_SCALE = 5;

  var CSS = [
    '.agz{position:fixed;inset:0;z-index:2147483000;background:#06100c;display:none;flex-direction:column;overscroll-behavior:contain;font-family:inherit}',
    '.agz.on{display:flex}',
    '.agz-top{display:flex;align-items:center;gap:8px;padding:10px 12px;color:#f4e4b6;font-size:12.5px;font-weight:800}',
    '.agz-btn{background:rgba(255,255,255,.13);border:0;color:#fff;min-width:42px;height:42px;padding:0 10px;border-radius:12px;font-size:19px;line-height:1;cursor:pointer;display:inline-flex;align-items:center;justify-content:center;font-family:inherit}',
    '.agz-btn:active{transform:translateY(1px)}',
    '.agz-btn[data-a="close"]{background:rgba(250,204,21,.92);color:#0b2e22;font-weight:900}',
    '.agz-sp{flex:1}',
    '.agz-count{color:#f4e4b6;font-weight:900;font-size:12.5px;letter-spacing:.5px;direction:ltr;unicode-bidi:isolate}',
    '.agz-stage{position:relative;flex:1;overflow:hidden;touch-action:none;cursor:grab}',
    '.agz-stage.drag{cursor:grabbing}',
    '.agz-img{position:absolute;left:0;top:0;transform-origin:0 0;user-select:none;-webkit-user-select:none;-webkit-user-drag:none;touch-action:none;max-width:none;max-height:none}',
    '.agz-nav{position:absolute;top:50%;transform:translateY(-50%);width:46px;height:64px;border:0;border-radius:14px;background:rgba(255,255,255,.14);color:#fff;font-size:26px;line-height:1;cursor:pointer;display:none;align-items:center;justify-content:center}',
    '.agz.on .agz-nav{display:flex}',
    '.agz-prev{inset-inline-start:8px}',
    '.agz-next{inset-inline-end:8px}',
    '.agz-cap{padding:8px 16px 18px;color:#e8f0e9;font-size:12.5px;line-height:1.7;text-align:center}',
    '.agz-cap b{color:#facc15;font-weight:900}',
    '.agz-cap .cr{display:block;color:#9fb3a4;font-size:11px;margin-top:3px}',
    '.agz-cap em{font-style:normal;color:#f4e4b6;display:block;font-size:11px}',
    '.agz-cap .agz-go{display:inline-block;margin-top:7px;background:#facc15;color:#0b2e22;font-weight:900;text-decoration:none;border-radius:999px;padding:7px 15px;font-size:12.5px}',
    'figure img{cursor:zoom-in}',
    '@media(max-width:600px){.agz-btn{height:44px}.agz-cap{font-size:12px}}'
  ].join('\n');

  var overlay, stage, imgEl, capEl, cntEl;
  var list = [], idx = -1;
  var s = 1, x = 0, y = 0, baseW = 0, baseH = 0, natW = 0, natH = 0;
  var pts = {}, pinch = null, dragStart = null, lastTap = 0, lastTapXY = null;

  function injectCSS() {
    if (document.getElementById('agz-css')) return;
    var st = document.createElement('style');
    st.id = 'agz-css';
    st.textContent = CSS;
    document.head.appendChild(st);
  }

  /* الصور اللي بتتكبر: أي صورة محتوى (مش لوجو ولا أيقونة ولا صورة جوه عارض تاني) */
  var SKIP = 'header, footer, #ag-splash, .agz, [data-nozoom], a[data-full], .g5, .g5a, .lb, #lb, .lightbox, .no-zoom';

  function eligible(im) {
    if (!im || im.tagName !== 'IMG') return false;
    if (im.hasAttribute('data-nozoom')) return false;
    if (im.closest(SKIP)) return false;
    if (/logo|icon|avatar|favicon/i.test(im.className || '')) return false;
    var r = im.getBoundingClientRect();
    return r.width >= MIN_W && r.height >= 55;
  }

  function collect() {
    list = [].slice.call(document.querySelectorAll('img')).filter(eligible);
  }

  function arNum(n) {
    return String(n).replace(/\d/g, function (d) { return '٠١٢٣٤٥٦٧٨٩'[d]; });
  }

  function capHTML(im) {
    var fig = im.closest('figure');
    var fc = fig && fig.querySelector('figcaption');
    var out = (fc && fc.innerHTML.trim()) ? fc.innerHTML :
      (im.getAttribute('alt') ? '<b>' + im.getAttribute('alt') + '</b>' : '');
    /* لو الصورة جوّه لينك: نسيب للزائر طريق للصفحة أو الصورة الكاملة */
    var a = im.closest('a[href]');
    if (a) {
      var href = a.getAttribute('href') || '';
      var isImg = /\.(jpe?g|png|webp|gif|avif|svg)(\?|$)/i.test(href);
      out += '<a class="agz-go" href="' + href + '"' + (isImg ? ' target="_blank" rel="noopener"' : '') + '>' +
        (isImg ? 'افتح الصورة بالحجم الكامل ↗' : 'افتح صفحة التفاصيل ←') + '</a>';
    }
    return out;
  }

  function build() {
    injectCSS();
    overlay = document.createElement('div');
    overlay.className = 'agz';
    overlay.setAttribute('role', 'dialog');
    overlay.setAttribute('aria-modal', 'true');
    overlay.setAttribute('aria-label', 'تكبير الصورة');
    overlay.innerHTML =
      '<div class="agz-top">' +
        '<button type="button" class="agz-btn" data-a="close" aria-label="إغلاق">✕</button>' +
        '<span class="agz-count"></span>' +
        '<span class="agz-sp"></span>' +
        '<button type="button" class="agz-btn" data-a="out" aria-label="تصغير">−</button>' +
        '<button type="button" class="agz-btn" data-a="reset" aria-label="الحجم الأصلي">⟲</button>' +
        '<button type="button" class="agz-btn" data-a="in" aria-label="تكبير">+</button>' +
      '</div>' +
      '<div class="agz-stage">' +
        '<img class="agz-img" alt="">' +
        '<button type="button" class="agz-nav agz-prev" data-a="prev" aria-label="الصورة اللي قبلها">›</button>' +
        '<button type="button" class="agz-nav agz-next" data-a="next" aria-label="الصورة اللي بعدها">‹</button>' +
      '</div>' +
      '<div class="agz-cap"></div>';
    document.body.appendChild(overlay);
    stage = overlay.querySelector('.agz-stage');
    imgEl = overlay.querySelector('.agz-img');
    capEl = overlay.querySelector('.agz-cap');
    cntEl = overlay.querySelector('.agz-count');
    overlay.addEventListener('click', function (e) {
      var b = e.target.closest('[data-a]');
      if (!b) {
        if (e.target === overlay || e.target === stage) close();
        return;
      }
      var a = b.getAttribute('data-a');
      if (a === 'close') close();
      else if (a === 'in') zoomBy(1.6);
      else if (a === 'out') zoomBy(1 / 1.6);
      else if (a === 'reset') fit();
      else if (a === 'prev') step(1);
      else if (a === 'next') step(-1);
    });
    imgEl.addEventListener('load', function () {
      natW = imgEl.naturalWidth || 1;
      natH = imgEl.naturalHeight || 1;
      fit();
    });
    imgEl.addEventListener('error', function () { fit(); });
    bindGestures();
    window.addEventListener('resize', function () {
      if (!overlay.classList.contains('on')) return;
      var keep = s;
      fit(true);
      if (keep !== 1) setScale(keep, stage.clientWidth / 2, stage.clientHeight / 2);
    });
  }

  function fit(keepPos) {
    var sw = stage.clientWidth, sh = stage.clientHeight;
    var r = Math.min((sw - 12) / natW, (sh - 12) / natH, 1.6);
    baseW = Math.max(40, natW * r);
    baseH = Math.max(40, natH * r);
    imgEl.style.width = baseW + 'px';
    imgEl.style.height = baseH + 'px';
    if (!keepPos) { s = 1; x = 0; y = 0; }
    apply();
  }

  function clamp() {
    var sw = stage.clientWidth, sh = stage.clientHeight;
    var w = baseW * s, h = baseH * s;
    if (w <= sw) x = (sw - w) / 2;
    else x = Math.min(0, Math.max(sw - w, x));
    if (h <= sh) y = (sh - h) / 2;
    else y = Math.min(0, Math.max(sh - h, y));
  }

  function apply() {
    clamp();
    imgEl.style.transform = 'translate(' + x + 'px,' + y + 'px) scale(' + s + ')';
  }

  function setScale(ns, cx, cy) {
    ns = Math.min(MAX_SCALE, Math.max(1, ns));
    var sw = stage.clientWidth, sh = stage.clientHeight;
    if (cx == null) { cx = sw / 2; cy = sh / 2; }
    /* نقطة الصورة اللي تحت المؤشر تفضل تحته */
    var px = (cx - x) / s, py = (cy - y) / s;
    s = ns;
    if (s <= 1) { x = 0; y = 0; }
    else { x = cx - s * px; y = cy - s * py; }
    apply();
  }

  function zoomBy(k) {
    var sw = stage.clientWidth, sh = stage.clientHeight;
    setScale(s * k, sw / 2, sh / 2);
  }

  function show() {
    var im = list[idx];
    if (!im) return;
    s = 1; x = 0; y = 0; baseW = 0; baseH = 0;
    imgEl.style.width = 'auto';
    imgEl.style.height = 'auto';
    imgEl.setAttribute('alt', im.getAttribute('alt') || '');
    capEl.innerHTML = capHTML(im);
    cntEl.textContent = arNum(idx + 1) + ' من ' + arNum(list.length);
    imgEl.src = im.currentSrc || im.src;
    /* تحميل الصور اللي جنبها */
    [-1, 1].forEach(function (d) {
      var n = list[idx + d];
      if (n) { var p = new Image(); p.src = n.currentSrc || n.src; }
    });
  }

  function step(d) {
    if (!list.length) return;
    idx = (idx + d + list.length) % list.length;
    show();
  }

  function open(im) {
    collect();
    var i = list.indexOf(im);
    if (i < 0) { collect(); i = list.indexOf(im); }
    if (i < 0) return;
    idx = i;
    if (!overlay) build();
    overlay.classList.add('on');
    document.documentElement.style.overflow = 'hidden';
    document.body.style.overflow = 'hidden';
    show();
    var cb = overlay.querySelector('[data-a="close"]');
    if (cb) cb.focus({ preventScroll: true });
  }

  function close() {
    if (!overlay) return;
    overlay.classList.remove('on');
    document.documentElement.style.overflow = '';
    document.body.style.overflow = '';
    imgEl.removeAttribute('src');
  }

  function bindGestures() {
    stage.addEventListener('wheel', function (e) {
      e.preventDefault();
      var r = stage.getBoundingClientRect();
      setScale(s * Math.exp(-e.deltaY * 0.0022), e.clientX - r.left, e.clientY - r.top);
    }, { passive: false });

    stage.addEventListener('pointerdown', function (e) {
      pts[e.pointerId] = { x: e.clientX, y: e.clientY };
      if (stage.setPointerCapture) { try { stage.setPointerCapture(e.pointerId); } catch (err) {} }
      var n = Object.keys(pts).length;
      if (n === 1) {
        dragStart = { x: e.clientX, y: e.clientY, sx: x, sy: y, t: Date.now(), moved: false };
      } else if (n === 2) {
        var p = Object.keys(pts).map(function (k) { return pts[k]; });
        pinch = { d: Math.hypot(p[0].x - p[1].x, p[0].y - p[1].y), s: s };
        dragStart = null;
      }
      stage.classList.add('drag');
    });

    stage.addEventListener('pointermove', function (e) {
      if (!pts[e.pointerId]) return;
      pts[e.pointerId] = { x: e.clientX, y: e.clientY };
      var keys = Object.keys(pts);
      if (keys.length >= 2 && pinch) {
        var p = keys.slice(0, 2).map(function (k) { return pts[k]; });
        var d = Math.hypot(p[0].x - p[1].x, p[0].y - p[1].y);
        var r = stage.getBoundingClientRect();
        var mx = (p[0].x + p[1].x) / 2 - r.left, my = (p[0].y + p[1].y) / 2 - r.top;
        if (pinch.d > 0) setScale(pinch.s * (d / pinch.d), mx, my);
        return;
      }
      if (dragStart && s > 1) {
        var dx = e.clientX - dragStart.x, dy = e.clientY - dragStart.y;
        if (Math.abs(dx) + Math.abs(dy) > 4) dragStart.moved = true;
        x = dragStart.sx + dx;
        y = dragStart.sy + dy;
        apply();
      } else if (dragStart) {
        if (Math.abs(e.clientX - dragStart.x) > 8) dragStart.moved = true;
      }
    });

    function endPointer(e) {
      var was = dragStart;
      delete pts[e.pointerId];
      if (Object.keys(pts).length < 2) pinch = null;
      if (!Object.keys(pts).length) stage.classList.remove('drag');
      if (!was) return;
      dragStart = null;
      var dx = e.clientX - was.x, dy = e.clientY - was.y, dt = Date.now() - was.t;
      if (s <= 1 && Math.abs(dx) > 55 && Math.abs(dx) > Math.abs(dy) * 1.4 && dt < 800) {
        /* سحب باللمس وانت مش مكبّر = تنقّل بين الصور (RTL: سحب لبرّه = اللي بعدها) */
        step(dx > 0 ? -1 : 1);
        return;
      }
      if (!was.moved && dt < 320) {
        var now = Date.now();
        if (lastTap && now - lastTap < 330 && lastTapXY &&
            Math.abs(e.clientX - lastTapXY[0]) < 40 && Math.abs(e.clientY - lastTapXY[1]) < 40) {
          var r = stage.getBoundingClientRect();
          if (s > 1) { s = 1; x = 0; y = 0; apply(); }
          else setScale(2.6, e.clientX - r.left, e.clientY - r.top);
          lastTap = 0;
        } else {
          lastTap = now;
          lastTapXY = [e.clientX, e.clientY];
        }
      }
    }
    stage.addEventListener('pointerup', endPointer);
    stage.addEventListener('pointercancel', endPointer);

    document.addEventListener('keydown', function (e) {
      if (!overlay || !overlay.classList.contains('on')) return;
      if (e.key === 'Escape') { close(); }
      else if (e.key === 'ArrowLeft') { step(1); }
      else if (e.key === 'ArrowRight') { step(-1); }
      else if (e.key === '+' || e.key === '=') { zoomBy(1.4); }
      else if (e.key === '-') { zoomBy(1 / 1.4); }
      else if (e.key === '0') { fit(); }
    });
  }

  document.addEventListener('click', function (e) {
    var t = e.target;
    if (!t) return;
    if (t.tagName !== 'IMG') {
      var a = t.closest ? t.closest('a[data-zoom]') : null;
      if (!a) return;
      t = a.querySelector('img');
      if (!t) return;
    }
    if (!eligible(t)) return;
    e.preventDefault();
    open(t);
  }, false);

  injectCSS();
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', collect);
  } else {
    collect();
  }

  window.AGZoom = { open: open, close: close, refresh: collect };
})();
