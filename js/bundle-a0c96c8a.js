/* js/amrad-render.js */
/* اجروتيك — يعرض كروت الأمراض من ملفات data/amrad/<key>.json على دفعات (٢٤ كارت) */
(function () {
  'use strict';
  var PAGE = 24;
  var SECT = { fungal: 'الأمراض الفطرية', bacterial: 'الأمراض البكتيرية', viral: 'الأمراض الفيروسية',
               nematode: 'النيماتودا', other: 'أخرى', insects: 'الحشرات والآفات', deficiency: 'نقص العناصر' };
  var cache = {};
  var state = { crop: '', kind: 'all', shown: PAGE, q: '', data: null, key: '', noimg: false };
  var WHY = {};
  var noBtn = null;
  var host, tabs, q, cnt, empty, titleEl, picker, view, back;

  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c];
    });
  }
  function bidiSafe(t) {
    var s = String(t == null ? '' : t), out = '', buf = '', mode = null;
    function flush() {
      if (!buf) return;
      out += (mode === 'ltr') ? '<bdi dir="ltr">' + esc(buf) + '</bdi>' : esc(buf);
      buf = '';
    }
    for (var i = 0; i < s.length; i++) {
      var ch = s.charAt(i);
      var m = /[\u0600-\u06FF\u0750-\u077F\uFB50-\uFDFF\uFE70-\uFEFF]/.test(ch) ? 'rtl' : 'ltr';
      if (m !== mode) { flush(); mode = m; }
      buf += ch;
    }
    flush();
    return out;
  }
  function bullets(t) {
    var s = String(t == null ? '' : t).replace(/\r/g, '');
    s = s.replace(/^[ \t]*\*+[ \t]*/gm, '\u2022 ');
    s = s.replace(/[ \t]*\*+[ \t]*/g, ' ');
    return s.replace(/\u2022\s*\u2022/g, '\u2022').replace(/[ \t]+$/gm, '');
  }
  function norm(s) {
    return (s || '').replace(/[\u064B-\u0652\u0640]/g, '').replace(/[\u0623\u0625\u0622]/g, '\u0627')
      .replace(/\u0649/g, '\u064A').replace(/\u0629/g, '\u0647').replace(/\s+/g, ' ').trim();
  }
  function whyOf(name) {
    return WHY[norm(name)] === 'notfound'
      ? '<span class="am-noimg-why notfound">مفيش صورة مطابقة</span>'
      : '<span class="am-noimg-why searching">صورة قيد التوثيق</span>';
  }

  function shareURL(c, cid) {
    var base = location.origin + location.pathname;
    return base + '?crop=' + encodeURIComponent(state.key || '') + '#' + cid;
  }

  function shareHTML(c, cid) {
    var url = shareURL(c, cid);
    var txt = (c.name || '') + ' — ' + (c.crop || '') + '\n' + url;
    var wa = 'https://wa.me/?text=' + encodeURIComponent(txt);
    return '<div class="am-share-row">' +
      '<a class="am-share" href="' + esc(wa) + '" target="_blank" rel="noopener" ' +
      'aria-label="ابعت الكارت على واتساب"><svg viewBox="0 0 24 24" width="15" height="15" fill="currentColor" aria-hidden="true">' +
      '<path d="M12.04 2C6.58 2 2.13 6.45 2.13 11.91c0 1.75.46 3.45 1.32 4.95L2 22l5.25-1.38a9.9 9.9 0 0 0 4.79 1.22h.01c5.46 0 9.91-4.45 9.91-9.91S17.5 2 12.04 2zm0 18.02c-1.5 0-2.97-.4-4.26-1.16l-.3-.18-3.12.82.83-3.04-.2-.31a8.1 8.1 0 0 1-1.24-4.32c0-4.48 3.65-8.13 8.14-8.13 2.17 0 4.21.85 5.74 2.38a8.07 8.07 0 0 1 2.38 5.75c0 4.49-3.65 8.13-8.13 8.13zm4.47-6.09c-.24-.12-1.45-.72-1.68-.8-.22-.08-.39-.12-.55.12-.16.25-.63.8-.78.97-.14.16-.28.18-.52.06-.24-.12-1.03-.38-1.96-1.21-.72-.65-1.21-1.45-1.35-1.69-.14-.25-.02-.38.11-.5.11-.11.25-.28.37-.42.12-.14.16-.24.24-.4.08-.16.04-.31-.02-.43-.06-.12-.55-1.33-.76-1.82-.2-.48-.4-.42-.55-.42h-.47c-.16 0-.42.06-.64.31-.22.25-.84.82-.84 2 0 1.18.86 2.32.98 2.48.12.16 1.69 2.58 4.1 3.62.57.25 1.02.4 1.37.51.58.18 1.1.16 1.52.1.46-.07 1.45-.59 1.65-1.17.2-.57.2-1.06.14-1.17-.06-.1-.22-.16-.46-.28z"/></svg>' +
      '<span>مشاركة</span></a></div>';
  }

  function cardHTML(c) {
    var cid = 'c-' + encodeURIComponent(String(c.name || ''));
    var h = '<article class="fg-card' + (c.bulletin ? ' bulletin' : '') + '" id="' + esc(cid) + '" data-name="' + esc(c.name) + '" data-crop="' + esc(c.crop) + '">';
    var ims = c.images || [];
    var creds = c.img_srcs || [];
    var cred = function (n) { return creds[n] || c.img_src || ''; };
    if (ims.length) {
      h += '<div class="fg-media"><button type="button" data-full="' + esc(ims[0]) + '" aria-label="تكبير الصورة"><img class="am-main" src="' + esc(ims[0]) +
        '" alt="' + esc(c.name) + '" loading="lazy" decoding="async"></button></div>';
      if (ims.length > 1) {
        h += '<div class="am-thumbs">' + ims.map(function (i, n) {
          return '<button type="button" class="am-th" data-src="' + esc(i) + '" data-full="' + esc(i) + '" data-credit="' + esc(cred(n)) +
            '" aria-pressed="' + (n === 0 ? 'true' : 'false') + '"><img src="' + esc(i) + '" alt="' + esc(c.name) + '" loading="lazy"></button>';
        }).join('') + '</div>';
      }
    }
    var _c0 = cred(0);
    h += '<div class="fg-body"><h2>' + esc(c.name) + '</h2><div class="fg-meta">' +
      '<span class="fg-badge crop">' + esc(c.crop) + '</span>' +
      '<span class="fg-badge kind">' + esc(c.kind) + '</span></div>';
    if (!ims.length && !c.bulletin) h += whyOf(c.name);
    if (c.en) h += '<p class="fg-en" style="font-size:12px;color:#5a6b62;margin:2px 0 6px">' + esc(c.en) + '</p>';
    if (c.symptoms) h += '<h3>الأعراض</h3><p style="white-space:pre-line;line-height:1.9">' + esc(bullets(c.symptoms)) + '</p>';
    if (c.cause) h += '<h3>الأسباب</h3><p style="white-space:pre-line;line-height:1.9">' + esc(bullets(c.cause)) + '</p>';
    if (c.fruit) h += '<h3>على الثمرة</h3><p style="white-space:pre-line;line-height:1.9">' + esc(bullets(c.fruit)) + '</p>';
    if (c.diff) h += '<h3>الفرق عن الشبيه</h3><p style="white-space:pre-line;line-height:1.9">' + esc(bullets(c.diff)) + '</p>';
    if (c.control) h += '<h3>المكافحة</h3><p style="white-space:pre-line;line-height:1.9">' + esc(bullets(c.control)) + '</p>';
    var acts = c.actives || [];
    if (acts.length || !c.bulletin) {
      h += '<h3>المواد الفعالة</h3>';
      if (acts.length) {
        h += '<table class="fg-table am-t5"><thead><tr><th>المادة الفعالة</th>' +
             '<th>المعدل</th><th>فترة الأمان</th></tr></thead><tbody>';
        acts.forEach(function (r) {
          h += '<tr><td>' + esc(r.actives) + '</td>' +
               '<td>' + esc(r.rate || '—') + '</td><td>' + esc(r.phi || 'حسب المستحضر') + '</td></tr>';
        });
        h += '</tbody></table>';
      } else {
        h += '<p class="fg-note">مفيش مستحضر مسجّل في الأدلة.</p>';
      }
    }
    var mats = (c.materials || []).filter(function (m) { return m && typeof m === 'object'; });
    if (mats.length) {
      h += '<h3>المواد المضافة</h3><table class="fg-table"><thead><tr><th>الاسم</th><th>المحتوى</th><th>الاستخدام</th></tr></thead><tbody>' +
        mats.map(function (m) {
          return '<tr><td>' + esc(m.name) + '</td><td>' + esc(m.content) + '</td><td>' + esc(m.use) + '</td></tr>';
        }).join('') + '</tbody></table>';
    }
    if (c.note && c.note !== 'المستحضرات والجرعات كما وردت في النشرة.') h += c.bulletin
      ? '<div class="fg-note am-warn" role="note" style="margin-top:12px;padding:10px 12px;border-right:4px solid #E8710A;background:#FFF6EC;color:#6B3E06;font-size:13px;line-height:1.85;border-radius:6px">' +
        '<b style="display:block;margin-bottom:4px">' + (/تسجيل|مسجل/.test(c.note) ? 'تنبيه التسجيل' : 'ملاحظة المصدر') + '</b>' + esc(c.note) + '</div>'
      : '<p class="fg-note">' + esc(c.note) + '</p>';
    if (_c0) {
      var credLines = ims.map(function (x, n) {
        var raw = String(cred(n) || '').replace(/\s+/g, ' ').trim();
        var cap = '', src = raw;
        var mm = raw.match(/^(.*?)\s*المصدر\s*:\s*(.+)$/);
        if (mm) { cap = mm[1].trim(); src = mm[2].trim(); }
        var line = '<div style="margin-top:6px">' +
          (ims.length > 1 ? '<b style="display:block;color:#2A6B2C;font-size:11px">' + esc('صورة ' + (n + 1)) + '</b>' : '');
        if (cap) line += '<span dir="rtl" style="display:block;text-align:right;font-size:11.5px;color:#3d4a3f;line-height:1.8">' + esc(cap) + '</span>';
        line += '<span dir="ltr" style="display:block;text-align:left;unicode-bidi:plaintext;font-size:11px;color:#5a6b62;line-height:1.8">' + esc(src) + '</span></div>';
        return line;
      }).join('');
      h += '<div class="fg-src am-src" style="margin-top:12px;padding-top:8px;border-top:1px solid #e4e9dd">' +
        '<b style="display:block;color:#1E4620;font-size:11.5px;margin-bottom:2px">مصدر الصور</b>' + credLines + '</div>';
    }
    h += shareHTML(c, cid);
    return h + '</div></article>';
  }

  function cardsFor() {
    var t = norm(state.q), out = [];
    (state.data || []).forEach(function (c) {
      if (state.kind !== 'all' && c.sec !== state.kind) return;
      if (t && norm(c.name).indexOf(t) < 0) return;
      if (state.noimg && (c.images || []).length) return;
      out.push(c);
    });
    return out;
  }

  function render() {
    var t = norm(state.q);
    var list = cardsFor();
    var shown = list.slice(0, state.shown);
    var rest = list.length - shown.length;
    var title = state.kind === 'all' ? 'كل الأمراض' : (SECT[state.kind] || '');
    host.innerHTML = '<div class="am-kind" data-sec="' + esc(state.kind) + '">' +
      '<h2 class="am-sech">' + esc(title) + ' <span>(' + list.length + '</span></h2>' +
      '<div class="am-grid">' + shown.map(cardHTML).join('') + '</div></div>';
    var b = document.getElementById('am-pager');
    b.hidden = rest <= 0;
    if (rest > 0) b.textContent = 'شوف المزيد (' + rest + ')';
    if (cnt) cnt.textContent = list.length + (state.kind === 'insects' ? ' آفة' : (state.kind === 'deficiency' ? ' نقص' : ' مرض'));
    if (empty) empty.hidden = list.length > 0;
    if (noBtn) {
      var ni = (state.data || []).filter(function (c) {
        if (state.kind !== 'all' && c.sec !== state.kind) return false;
        if (t && norm(c.name).indexOf(t) < 0) return false;
        return !(c.images || []).length;
      }).length;
      noBtn.querySelector('b').textContent = ni;
      noBtn.style.display = ni ? '' : 'none';
      noBtn.querySelector('span').textContent = state.noimg ? 'عرض كل الأمراض' : 'أمراض من غير صورة';
      noBtn.setAttribute('aria-pressed', state.noimg ? 'true' : 'false');
      noBtn.hidden = false;
    }
  }

  function load(key) {
    if (cache[key]) return Promise.resolve(cache[key]);
    return fetch('data/amrad/' + key + '.json', { cache: 'force-cache' }).then(function (r) { return r.json(); })
      .then(function (d) { cache[key] = d; return d; });
  }

  function open(crop, key) {
    state.crop = crop; state.key = key; state.kind = 'all'; state.shown = PAGE; state.q = ''; state.noimg = false;
    if (q) q.value = '';
    picker.hidden = true; view.hidden = false;
    if (titleEl) titleEl.textContent = 'أمراض ' + crop;
    load(key).then(function (d) {
      state.data = d;
      var counts = {};
      d.forEach(function (c) { counts[c.sec] = (counts[c.sec] || 0) + 1; });
      tabs.forEach(function (b) {
        var k = b.getAttribute('data-sec');
        var n = counts[k] || 0;
        b.querySelector('span').textContent = n + (k === 'insects' ? ' آفة' : (k === 'deficiency' ? ' نقص' : ' مرض'));
        b.hidden = n === 0;
        b.setAttribute('aria-selected', k === 'all' ? 'true' : 'false');
      });
      render();
      window.scrollTo({ top: view.offsetTop - 20, behavior: 'smooth' });
    });
  }

  function boot() {
    picker = document.getElementById('am-pick') || document.getElementById('am-crops');
    view = document.getElementById('am-view');
    host = document.getElementById('am-host');
    titleEl = document.getElementById('am-title');
    cnt = document.getElementById('am-count');
    q = document.getElementById('am-q');
    empty = document.getElementById('am-empty');
    back = document.getElementById('am-back');
    tabs = [].slice.call(document.querySelectorAll('.am-tab'));
    if (!host || !picker) return;
    var pager = document.createElement('button');
    pager.type = 'button'; pager.className = 'am-pager'; pager.id = 'am-pager'; pager.hidden = true;
    pager.addEventListener('click', function () { state.shown += PAGE; render(); });
    host.parentNode.insertBefore(pager, host.nextSibling);

    noBtn = document.createElement('button');
    noBtn.type = 'button'; noBtn.className = 'am-noimg-btn';
    noBtn.setAttribute('aria-pressed', 'false');
    noBtn.innerHTML = '<span>أمراض من غير صورة</span> <b>0</b>';
    noBtn.addEventListener('click', function () { state.noimg = !state.noimg; state.shown = PAGE; render(); });
    var anch = q || host;
    anch.parentNode.insertBefore(noBtn, anch.nextSibling);

    fetch('data/amrad-noimg-status.json', { cache: 'force-cache' }).then(function (r) { return r.json(); })
      .then(function (d) { (d.notfound || []).forEach(function (n) { WHY[norm(n)] = 'notfound'; }); render(); })
      .catch(function () {});

    [].slice.call(picker.querySelectorAll('.am-pick, .am-crop')).forEach(function (b) {
      b.addEventListener('click', function () { open(b.getAttribute('data-crop'), b.getAttribute('data-key')); });
    });
    tabs.forEach(function (b) {
      b.addEventListener('click', function () {
        state.kind = b.getAttribute('data-sec'); state.shown = PAGE;
        tabs.forEach(function (x) { x.setAttribute('aria-selected', x === b ? 'true' : 'false'); });
        render();
      });
    });
    if (back) back.addEventListener('click', function () { view.hidden = true; picker.hidden = false; window.scrollTo({ top: 0, behavior: 'smooth' }); });
    if (q) q.addEventListener('input', function () { state.q = q.value; state.shown = PAGE; render(); });
    fetch('data/amrad/index.json', { cache: 'force-cache' }).then(function (r) { return r.json(); }).then(function (idx) {
      var map = {}, total = 0;
      (idx.crops || []).forEach(function (c) { map[c.ar] = c.n; total += c.n; });
      [].slice.call(picker.querySelectorAll('.am-pick, .am-crop')).forEach(function (b) {
        var n = map[b.getAttribute('data-crop')];
        var ct = b.querySelector('.ct');
        if (n && ct) ct.textContent = n;
      });
      var qs = new URLSearchParams(location.search);
      var wantCrop = qs.get('crop');
      if (wantCrop) {
        var pb = [].slice.call(picker.querySelectorAll('.am-pick, .am-crop')).filter(function (b) {
          return b.getAttribute('data-key') === wantCrop;
        })[0];
        if (pb) { open(pb.getAttribute('data-crop'), wantCrop); if (qs.get('noimg') === '1') { state.noimg = true; render(); } }
      }
      var line = document.getElementById('am-total');
      if (line) line.textContent = 'اختار المحصول — ' + (idx.crops ? idx.crops.length : '') + ' محصول — ' + total + ' كارت مرض';
      var intro = document.getElementById('am-intro-total');
      if (intro && total) intro.textContent = String(total).replace(/[0-9]/g, function (d) {
        return '٠١٢٣٤٥٦٧٨٩'[d];
      });
    }).catch(function () {});

  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot); else boot();
})();

;
/* js/img-zoom.js */
/* اجروتيك — تكبير الصور: lightbox بزوم باللمس والماوس، وإغلاق بس.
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

;
/* js/am-gal.js */
/* أجروتك — جاليري صور الكارت: الصورة الرئيسية + صور مصغّرة، وكريدت كل صورة يظهر معاها */
(function () {
  'use strict';
  function css() {
    if (document.getElementById('amgal-css')) return;
    var s = document.createElement('style');
    s.id = 'amgal-css';
    s.textContent = ''
      + '.am-thumbs{display:flex;gap:5px;flex-wrap:wrap;padding:7px 9px 0}'
      + '.am-th{width:52px;height:40px;padding:0;border:2px solid #dcd7c6;border-radius:8px;overflow:hidden;'
      + 'background:#f2efe4;cursor:pointer;flex:0 0 auto}'
      + '.am-th[aria-pressed="true"]{border-color:#c8a34a;box-shadow:0 0 0 1px #c8a34a inset}'
      + '.am-th img{display:block;width:100%;height:100%;object-fit:cover}'
      + '.am-src{transition:opacity .15s}'
      + '.am-media{position:relative}'
      + '.am-nav{position:absolute;top:50%;transform:translateY(-50%);width:34px;height:34px;border:0;border-radius:999px;'
      + 'background:rgba(6,26,19,.55);color:#fff;font-size:20px;line-height:1;font-weight:900;cursor:pointer;'
      + 'display:flex;align-items:center;justify-content:center;padding:0;z-index:3;'
      + '-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px)}'
      + '.am-nav:hover{background:rgba(6,26,19,.78)}'
      + '.am-nav[disabled]{opacity:0;pointer-events:none}'
      + '.am-prev{right:8px}.am-next{left:8px}'
      + '@media (max-width:640px){.am-nav{display:none}}'
      + '.am-media{touch-action:pan-y}'
      + '.am-galcount{font-size:11px;font-weight:900;color:#7a4a12;background:#fbf3dd;border:1px solid #e8d9b0;'
      + 'border-radius:999px;padding:1px 8px;margin:6px 9px 0;display:inline-block}';
    document.head.appendChild(s);
  }

  function pick(btn) {
    var card = btn.closest('.ct-row, .am-card, .fg-card');
    if (!card) return;
    var mainBtn = card.querySelector('.am-media .am-z') || card.querySelector('.fg-media button');
    var main = card.querySelector('.am-main');
    if (!main) return;
    var src = btn.getAttribute('data-src') || '';
    var full = btn.getAttribute('data-full') || src;
    var credit = btn.getAttribute('data-credit') || '';
    main.src = src;
    if (mainBtn) mainBtn.setAttribute('data-full', full);
    var line = card.querySelector('.am-src');
    if (line && credit) line.textContent = credit;
    var thumbs = card.querySelectorAll('.am-th');
    for (var i = 0; i < thumbs.length; i++) thumbs[i].setAttribute('aria-pressed', thumbs[i] === btn ? 'true' : 'false');
  }

  document.addEventListener('click', function (e) {
    var b = e.target.closest ? e.target.closest('.am-th') : null;
    if (!b) return;
    e.preventDefault();
    pick(b);
  });


  function nav(card, step) {
    var thumbs = card.querySelectorAll('.am-th');
    if (!thumbs.length) return;
    var i = 0;
    for (var k = 0; k < thumbs.length; k++) if (thumbs[k].getAttribute('aria-pressed') === 'true') i = k;
    var n = (i + step + thumbs.length) % thumbs.length;
    pick(thumbs[n]);
  }

  function wire(card) {
    if (!card || card.getAttribute('data-amnav') === '1') return;
    var media = card.querySelector('.am-media');
    var thumbs = card.querySelectorAll('.am-th');
    if (!media || thumbs.length < 2) return;
    card.setAttribute('data-amnav', '1');
    var b1 = document.createElement('button'), b2 = document.createElement('button');
    b1.className = 'am-nav am-prev'; b1.type = 'button'; b1.setAttribute('aria-label', 'الصورة السابقة'); b1.innerHTML = '&#8250;';
    b2.className = 'am-nav am-next'; b2.type = 'button'; b2.setAttribute('aria-label', 'الصورة التالية'); b2.innerHTML = '&#8249;';
    b1.addEventListener('click', function (e) { e.preventDefault(); e.stopPropagation(); nav(card, -1); });
    b2.addEventListener('click', function (e) { e.preventDefault(); e.stopPropagation(); nav(card, 1); });
    media.appendChild(b1); media.appendChild(b2);

    var x0 = null, y0 = null;
    media.addEventListener('touchstart', function (e) {
      if (e.touches.length !== 1) return;
      x0 = e.touches[0].clientX; y0 = e.touches[0].clientY;
    }, { passive: true });
    media.addEventListener('touchend', function (e) {
      if (x0 === null) return;
      var t = e.changedTouches[0];
      var dx = t.clientX - x0, dy = t.clientY - y0;
      x0 = null; y0 = null;
      if (Math.abs(dx) < 40 || Math.abs(dx) < Math.abs(dy) * 1.4) return;
      nav(card, dx > 0 ? -1 : 1);
    }, { passive: true });
  }

  function scan() {
    var medias = document.querySelectorAll('.am-media');
    for (var i = 0; i < medias.length; i++) {
      var card = medias[i].closest('.ct-row, .am-card, .fg-card') || medias[i].parentElement;
      wire(card);
    }
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function(){ css(); scan(); });
  else { css(); scan(); }
  setTimeout(scan, 1200);
  setTimeout(scan, 3000);
})();

;
/* js/hd-wx.js */
/* هيدر الرئيسية: الطقس + قرار الرش — Open-Meteo (مجاني، بدون مفتاح).
   نفس قواعد قرار الرش الموجودة في js/agro-weather.js:
   مطر دلوقتي → ما ينفعش · ريح > ١٥ كم/س → ما ينفعش · ريح > ١٠ → بحذر · غير كده → ينفع.
   لو الطلب فشل، الشريحة تفضل «—» ومفيش أرقام مخترعة. */
(function(){
  var PLACE='agrotech.weather.place', CACHE='agrotech.wx.cache.v2';
  var DEF={n:'الإسكندرية',lat:31.2001,lon:29.9187};
  var AR='٠١٢٣٤٥٦٧٨٩';
  function ar(s){ return String(s).replace(/\d/g,function(d){ return AR[+d]; }); }
  function place(){
    try{ var p=JSON.parse(localStorage.getItem(PLACE)||'null'); if(p&&p.lat) return p; }catch(e){}
    return DEF;
  }
  function cond(wc){
    if(wc===0) return 'صافي';
    if(wc===1) return 'صافي غالبًا';
    if(wc===2) return 'غائم جزئيًا';
    if(wc===3) return 'غائم';
    if(wc===45||wc===48) return 'شبورة';
    if(wc>=51&&wc<=57) return 'رذاذ';
    if(wc>=61&&wc<=67) return 'مطر';
    if(wc>=71&&wc<=77) return 'ثلج';
    if(wc>=80&&wc<=82) return 'زخات مطر';
    if(wc===85||wc===86) return 'زخات ثلج';
    if(wc>=95) return 'عاصفة رعدية';
    return '';
  }
  function icon(wc){
    if(wc<=1) return '<circle cx="12" cy="12" r="4.2"/><path d="M12 2v2.6M12 19.4V22M2 12h2.6M19.4 12H22M4.9 4.9l1.8 1.8M17.3 17.3l1.8 1.8M19.1 4.9l-1.8 1.8M6.7 17.3l-1.8 1.8"/>';
    if(wc<=3)  return '<path d="M7.5 18h9a3.5 3.5 0 0 0 .3-7 5 5 0 0 0-9.6-1A3.6 3.6 0 0 0 7.5 18z"/>';
    if(wc<=48) return '<path d="M4 9h10M6 13h13M4 17h11"/>';
    if(wc<=82) return '<path d="M7.5 14h9a3.5 3.5 0 0 0 .3-7 5 5 0 0 0-9.6-1A3.6 3.6 0 0 0 7.5 14z"/><path d="M9 17l-1 3M13 17l-1 3M17 17l-1 3"/>';
    return '<path d="M7.5 14h9a3.5 3.5 0 0 0 .3-7 5 5 0 0 0-9.6-1A3.6 3.6 0 0 0 7.5 14z"/><path d="M12 17l-1.5 3h3l-1.5 3"/>';
  }
  /* قرار الرش — نفس عتبات agro-weather.js */
  function spray(wind,rain){
    if(rain>0) return {k:'bad', t:'ما ينفعش ترش', why:'في مطر دلوقتي — الرشّ بيغسل بالمطر.'};
    if(wind>15) return {k:'bad', t:'ما ينفعش ترش', why:'الريح '+ar(Math.round(wind))+' كم/س — الرشّ بيتطاير.'};
    if(wind>10) return {k:'warn', t:'رشّ بحذر', why:'الريح متوسطة ('+ar(Math.round(wind))+' كم/س) — رش بضغط منخفض ورشة خشنة.'};
    return {k:'ok', t:'ينفع ترش', why:'الريح '+ar(Math.round(wind))+' كم/س ومفيش مطر — الظروف مناسبة.'};
  }
  function paint(d){
    var tEl=document.getElementById('wx-chip-t'), iEl=document.getElementById('wx-chip-i'),
        cEl=document.getElementById('wx-chip-c'), sEl=document.getElementById('spray-t'),
        sLink=document.getElementById('spray-link');
    if(tEl) tEl.textContent=ar(d.temp)+'°';
    if(cEl) cEl.textContent=d.cond||'';
    if(iEl&&typeof d.wc==='number') iEl.innerHTML=icon(d.wc);
    var sp=spray(d.wind,d.rain);
    if(sEl){ sEl.textContent=sp.t; }
    if(sLink){ sLink.setAttribute('data-k',sp.k); sLink.setAttribute('title',sp.t+' — '+sp.why+' تفاصيل على صفحة طقس اليوم.'); }
    var chip=document.getElementById('wx-chip');
    if(chip) chip.setAttribute('title',(d.place||'')+' · '+ar(d.temp)+'° '+(d.cond||'')+' · '+sp.t);
  }
  function go(){
    var tEl=document.getElementById('wx-chip-t'); if(!tEl) return;
    var p=place();
    try{
      var c=JSON.parse(localStorage.getItem(CACHE)||'null');
      if(c&&c.lat===p.lat&&(Date.now()-c.at)<20*60*1000){ paint(c); return; }
    }catch(e){}
    if(!window.fetch) return;
    var url='https://api.open-meteo.com/v1/forecast?latitude='+p.lat+'&longitude='+p.lon
      +'&current=temperature_2m,weather_code,wind_speed_10m,precipitation&timezone=auto';
    var ctl=(typeof AbortController!=='undefined')?new AbortController():null;
    var timer=setTimeout(function(){ if(ctl) ctl.abort(); },9000);
    fetch(url, ctl?{signal:ctl.signal}:{}).then(function(r){
      if(!r.ok) throw new Error('bad'); return r.json();
    }).then(function(res){
      clearTimeout(timer);
      var cur=res&&res.current; if(!cur) return;
      var v=cur.temperature_2m;
      if(typeof v!=='number'||!isFinite(v)) return;
      var d={temp:Math.round(v), wc:cur.weather_code, cond:cond(cur.weather_code),
             wind:(typeof cur.wind_speed_10m==='number'?cur.wind_speed_10m:0),
             rain:(typeof cur.precipitation==='number'?cur.precipitation:0),
             place:p.n, lat:p.lat, at:Date.now()};
      paint(d);
      try{ localStorage.setItem(CACHE,JSON.stringify(d)); }catch(e){}
    }).catch(function(){ clearTimeout(timer); });
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',go); else go();
})();

;
/* js/hd-day.js */
/* «مرض النهارده» — كارت صغير في هيدر الرئيسية بيدور على مرض مختلف كل يوم
   من صفحات مكتبة الموقع (اسم + صفحة + صورة حقيقية موجودة في الريبو).
   الاختيار بالتاريخ — مفيش أي بيانات مخترعة. */
(function(){
  var LIST = [{"n":"الأكاروس الأحمر الأوروبى","u":"disease-apple-european-red-mite-winter-eggs.html","i":"images/cards/apple--disease-apple-european-red-mite-winter-eggs.jpg"},{"n":"ابو دقيق الكرنب","u":"disease-cabbage-cabbage-white.html","i":"images/cards/cabbage--disease-cabbage-cabbage-white.jpg"},{"n":"البياض الدقيقى في الجزر","u":"disease-carrot-powdery-mildew.html","i":"images/cards/carrot--disease-carrot-powdery-mildew.jpg"},{"n":"نيماتودا تعقد الجذور في الجزر","u":"disease-carrot-root-knot-nematode.html","i":"images/cards/carrot--disease-carrot-root-knot-nematode.jpg"},{"n":"صانعات الأنفاق في الموالح","u":"disease-citrus-leafminer.html","i":"images/cards/citrus--disease-citrus-leafminer.jpg"},{"n":"صور من الموالح","u":"disease-citrus-photos.html","i":"images/disease-crops/citrus-leaf-mines.webp"},{"n":"نيماتودا التدهور البطئ (في الغرس الحديث)","u":"disease-citrus-slow-decline-nematode-new-planting.html","i":"images/pests/citrus-slow-decline-nematode.jpg"},{"n":"نيماتودا التدهور البطئ (في الأشجار المثمرة)","u":"disease-citrus-slow-decline-nematode.html","i":"images/cards/citrus--disease-citrus-slow-decline-nematode.jpg"},{"n":"موت البادرات في الخيار","u":"disease-cucumber-1.html","i":"images/disease-crops/cucumber-اعفان-الجذور-وموت-البادرات.jpg"},{"n":"فيروسات القرعيات في الخيار","u":"disease-cucumber-10.html","i":"images/disease-crops/cucumber-cmv-symptoms.jpg"},{"n":"البياض الزغبي في الخيار","u":"disease-cucumber-2.html","i":"images/disease-crops/cucumber-downy-mildew-2.jpg"},{"n":"البياض الدقيقي في الخيار","u":"disease-cucumber-3.html","i":"images/cucumber/البياض-الدقيقي.jpg"},{"n":"اللفحة الصمغية للساق في الخيار","u":"disease-cucumber-4.html","i":"images/disease-crops/zucchini-gummy-stem-blight.jpg"},{"n":"أنثراكنوز الخيار","u":"disease-cucumber-5.html","i":"images/disease-crops/cucumber-anthracnose.jpg"},{"n":"العفن الرمادي في الخيار","u":"disease-cucumber-6.html","i":"images/disease-crops/cucumber-botrytis-stem.webp"},{"n":"التبقع الزاوي البكتيري في الخيار","u":"disease-cucumber-7.html","i":"images/disease-crops/cuke-als.jpg"},{"n":"الذبول الفيوزاريومي في الخيار","u":"disease-cucumber-8.html","i":"images/heroes/cucumber.jpg"},{"n":"أعفان الجذور في الخيار","u":"disease-cucumber-9.html","i":"images/disease-crops/cucumber-belly-rot.webp"},{"n":"موت البادرات في الباذنجان","u":"disease-eggplant-1.html","i":"images/heroes/eggplant.jpg"},{"n":"فيروسات الباذنجان","u":"disease-eggplant-10.html","i":"images/heroes/eggplant.jpg"},{"n":"الذبول الفرتيسيليومي في الباذنجان","u":"disease-eggplant-2.html","i":"images/disease-crops/eggplant-vert.jpg"},{"n":"الذبول الفيوزاريومي في الباذنجان","u":"disease-eggplant-3.html","i":"images/heroes/eggplant.jpg"},{"n":"لفحة الفوموبسيس في الباذنجان","u":"disease-eggplant-4.html","i":"images/disease-crops/eggplant-phomopsis-fruit-rot.jpg"},{"n":"اللفحة المبكرة في الباذنجان","u":"disease-eggplant-5.html","i":"images/disease-crops/eggplant-alternaria-leaf-spot.jpg"},{"n":"البياض الدقيقي في الباذنجان","u":"disease-eggplant-6.html","i":"images/disease-crops/eggplant-powdery-mildew.png"},{"n":"العفن الرمادي في الباذنجان","u":"disease-eggplant-7.html","i":"images/heroes/eggplant.jpg"},{"n":"أعفان الجذور في الباذنجان","u":"disease-eggplant-8.html","i":"images/heroes/eggplant.jpg"},{"n":"الذبول البكتيري في الباذنجان","u":"disease-eggplant-9.html","i":"images/disease-crops/eggplant-bacterial_wilt.jpg"},{"n":"البياض الزغبى في الثوم","u":"disease-garlic-downy-mildew.html","i":"images/cards/garlic--disease-garlic-downy-mildew.jpg"},{"n":"البياض الزغبى في العنب","u":"disease-grape-downy-mildew.html","i":"images/cards/grape--disease-grape-downy-mildew.jpg"},{"n":"أعفان الثمار في العنب","u":"disease-grape-fruit-rot.html","i":"images/cards/grape--disease-grape-fruit-rot.jpg"},{"n":"البياض الدقيقى في العنب","u":"disease-grape-powdery-mildew.html","i":"images/cards/grape--disease-grape-powdery-mildew.jpg"},{"n":"التربس في العنب","u":"disease-grape-thrips.html","i":"images/cards/grape--disease-grape-thrips.jpg"},{"n":"تبقع الأوراق في الجوافة","u":"disease-guava-leaf-spot.html","i":"images/cards/guava--disease-guava-leaf-spot.jpg"},{"n":"البياض الدقيقى في الكركديه","u":"disease-hibiscus-powdery-mildew.html","i":"images/cards/hibiscus--disease-hibiscus-powdery-mildew.jpg"},{"n":"دودة ورق القطن في كوسة اللب","u":"disease-kousa-lub-cotton-leafworm.html","i":"images/cards/kousa-lub--disease-kousa-lub-cotton-leafworm.jpg"},{"n":"موت البادرات في الخس","u":"disease-lettuce-1.html","i":"images/heroes/lettuce.jpg"},{"n":"حروف الأوراق المحروقة في الخس","u":"disease-lettuce-10.html","i":"images/heroes/noimg-leaf-opt.jpg"},{"n":"البياض الزغبي في الخس","u":"disease-lettuce-2.html","i":"images/heroes/noimg-leaf-opt.jpg"},{"n":"العفن الرمادي في الخس","u":"disease-lettuce-3.html","i":"images/disease-crops/lettuce-gray-mold.jpg"},{"n":"التصلب الأبيض في الخس","u":"disease-lettuce-4.html","i":"images/heroes/lettuce.jpg"},{"n":"أعفان الجذور في الخس","u":"disease-lettuce-5.html","i":"images/heroes/lettuce.jpg"},{"n":"اللفحة السفلية في الخس","u":"disease-lettuce-6.html","i":"images/heroes/lettuce.jpg"},{"n":"التبقع الورقي في الخس","u":"disease-lettuce-7.html","i":"images/heroes/lettuce.jpg"},{"n":"العفن البكتيري الطري في الخس","u":"disease-lettuce-8.html","i":"images/heroes/lettuce.jpg"},{"n":"فيروسات الخس","u":"disease-lettuce-9.html","i":"images/disease-crops/lettuce-lmv.jpg"},{"n":"نقص الكالسيوم في المانجو","u":"disease-mango-calcium.html","i":"images/disease-crops/mango-fruit-stem-end.webp"},{"n":"البياض الدقيقي في البطيخ والشمام","u":"disease-melon-watermelon-powdery-mildew.html","i":"images/cards/melon-watermelon--disease-melon-watermelon-powdery-mildew.jpg"},{"n":"نيماتودا تعقد الجذور في البامية","u":"disease-okra-root-knot-nematode.html","i":"images/cards/okra--disease-okra-root-knot-nematode.jpg"},{"n":"تبقع الأوراق في الزيتون","u":"disease-olive-leaf-spot.html","i":"images/cards/olive--disease-olive-leaf-spot.jpg"},{"n":"الحشرات القشرية في الزيتون","u":"disease-olive-scale-insects.html","i":"images/cards/olive--disease-olive-scale-insects.jpg"},{"n":"العفن الأبيض في الثوم والبصل","u":"disease-onion-garlic-white-rot.html","i":"images/disease-crops/white-rot-garlic-bulbs.webp"},{"n":"العفن الأبيض في البصل","u":"disease-onion-white-rot.html","i":"images/cards/onion--disease-onion-white-rot.jpg"},{"n":"البياض الدقيقي في البسلة","u":"disease-pea-powdery-mildew.html","i":"images/cards/pea--disease-pea-powdery-mildew.jpg"},{"n":"الصدأ في البسلة","u":"disease-pea-rust.html","i":"images/cards/pea--disease-pea-rust.jpg"},{"n":"أعفان الثمار في الفول السوداني","u":"disease-peanut-fruit-rot.html","i":"images/cards/peanut--disease-peanut-fruit-rot.jpg"},{"n":"تبقع الأوراق في الفول السوداني","u":"disease-peanut-leaf-spot.html","i":"images/cards/peanut--disease-peanut-leaf-spot.jpg"},{"n":"نيماتودا تعقد الجذور في الفول السوداني","u":"disease-peanut-root-knot-nematode.html","i":"images/cards/peanut--disease-peanut-root-knot-nematode.jpg"},{"n":"الأشنات في الكمثرى","u":"disease-pear-lichens.html","i":"images/cards/pear--disease-pear-lichens.jpg"},{"n":"الحشرات القشرية في الكمثرى","u":"disease-pear-scale-insects.html","i":"images/cards/pear--disease-pear-scale-insects.jpg"},{"n":"البياض الدقيقي في الفلفل","u":"disease-pepper-powdery-mildew.html","i":"images/cards/pepper--disease-pepper-powdery-mildew.jpg"},{"n":"التربس في الفلفل","u":"disease-pepper-thrips.html","i":"images/cards/pepper--disease-pepper-thrips.jpg"},{"n":"الفلفل: الصدا الأبيض وحشرات","u":"disease-pepper-white-rust.html","i":"images/disease-crops/pepper-white-patches-leaf.webp"},{"n":"البق الدقيقي في الرمان","u":"disease-pomegranate-mealybug.html","i":"images/cards/pomegranate--disease-pomegranate-mealybug.jpg"},{"n":"الترناريا (التبقع البني) في البطاطس","u":"disease-potato-alternaria.html","i":"images/disease-crops/potato-alternaria-slide.webp"},{"n":"الساق السوداء (البلاك ليج) في البطاطس","u":"disease-potato-blackleg.html","i":"images/disease-crops/potato-blackleg-plant.webp"},{"n":"صور من حقل البطاطس","u":"disease-potato-field-photos.html","i":"images/disease-crops/potato-tuber-cracks-1.webp"},{"n":"اللفحة المتأخرة في البطاطس","u":"disease-potato-late-blight.html","i":"images/disease-crops/potato-late-blight.webp"},{"n":"البياض الزغبى في القرع العسلي","u":"disease-pumpkin-downy-mildew.html","i":"images/cards/pumpkin--disease-pumpkin-downy-mildew.jpg"},{"n":"البياض الدقيقى في القرع العسلي","u":"disease-pumpkin-powdery-mildew.html","i":"images/cards/pumpkin--disease-pumpkin-powdery-mildew.jpg"},{"n":"اللفحة في الأرز","u":"disease-rice-blight.html","i":"images/cards/rice--disease-rice-blight.jpg"},{"n":"العفن الأبيض (الاسكلروتيني) في الطماطم والفول","u":"disease-sclerotinia-tomato-bean.html","i":"images/disease-crops/sclerotinia-stem-sclerotia.webp"},{"n":"المن في بطيخ اللب","u":"disease-seedmelon-aphids.html","i":"images/cards/seedmelon--disease-seedmelon-aphids.jpg"},{"n":"دودة ورق القطن في الفراولة","u":"disease-strawberry-cotton-leafworm.html","i":"images/cards/strawberry--disease-strawberry-cotton-leafworm.jpg"},{"n":"أعفان الثمار في الفراولة","u":"disease-strawberry-fruit-rot.html","i":"images/cards/strawberry--disease-strawberry-fruit-rot.jpg"},{"n":"تبقع الأوراق في الفراولة","u":"disease-strawberry-leaf-spot.html","i":"images/cards/strawberry--disease-strawberry-leaf-spot.jpg"},{"n":"صور من الفراولة","u":"disease-strawberry-photos.html","i":"images/disease-crops/strawberry-crown-cut.webp"},{"n":"البياض الدقيقى في الفراولة","u":"disease-strawberry-powdery-mildew.html","i":"images/cards/strawberry--disease-strawberry-powdery-mildew.jpg"},{"n":"أعفان الجذور في الفراولة","u":"disease-strawberry-root-rot.html","i":"images/cards/strawberry--disease-strawberry-root-rot.jpg"},{"n":"تبقع الأوراق في بنجر السكر","u":"disease-sugarbeet-leaf-spot.html","i":"images/cards/sugarbeet--disease-sugarbeet-leaf-spot.jpg"},{"n":"صانعات الأنفاق في بنجر السكر","u":"disease-sugarbeet-leafminer.html","i":"images/cards/sugarbeet--disease-sugarbeet-leafminer.jpg"},{"n":"نيماتودا تعقد الجذور في بنجر السكر","u":"disease-sugarbeet-root-knot-nematode.html","i":"images/cards/sugarbeet--disease-sugarbeet-root-knot-nematode.jpg"},{"n":"أعفان الجذور في البطاطا","u":"disease-sweetpotato-root-rot.html","i":"images/cards/sweetpotato--disease-sweetpotato-root-rot.jpg"},{"n":"اللفحة المبكرة (البدرية) في الطماطم","u":"disease-tomato-early-blight.html","i":"images/pests/early-blight-tomato.jpg"},{"n":"العفن الرمادي في الطماطم","u":"disease-tomato-gray-mold.html","i":"images/disease-crops/tomato-gray-mold-canker.webp"},{"n":"اللفحة المتأخرة في الطماطم","u":"disease-tomato-late-blight.html","i":"images/heroes/leaf-tomato-opt.jpg"},{"n":"فيروس تبقع أوراق الطماطم TSWV","u":"disease-tomato-tswv-photo.html","i":"images/disease-crops/tomato-leaf-tswv.webp"},{"n":"التفحم السائب في القمح","u":"disease-wheat-loose-smut.html","i":"images/pests/loose-smut-wheat.jpg"},{"n":"موت البادرات في الكوسة","u":"disease-zucchini-1.html","i":"images/heroes/zucchini.jpg"},{"n":"عفن طرف الثمرة في الكوسة","u":"disease-zucchini-10.html","i":"images/heroes/zucchini.jpg"},{"n":"البياض الدقيقي في الكوسة","u":"disease-zucchini-2.html","i":"images/disease-crops/zucchini-powdery-mildew.jpg"},{"n":"البياض الزغبي في الكوسة","u":"disease-zucchini-3.html","i":"images/disease-crops/zucchini-downy-mildew.jpg"},{"n":"اللفحة الصمغية في الكوسة","u":"disease-zucchini-4.html","i":"images/disease-crops/zucchini-gummy-stem-blight.jpg"},{"n":"أنثراكنوز الكوسة","u":"disease-zucchini-5.html","i":"images/disease-crops/zucchini-anthracnose.jpg"},{"n":"العفن الطري في الكوسة","u":"disease-zucchini-6.html","i":"images/heroes/zucchini.jpg"},{"n":"التصلب الأبيض في الكوسة","u":"disease-zucchini-7.html","i":"images/heroes/zucchini.jpg"},{"n":"أعفان الجذور في الكوسة","u":"disease-zucchini-8.html","i":"images/heroes/zucchini.jpg"},{"n":"فيروسات الكوسة","u":"disease-zucchini-9.html","i":"images/disease-crops/zucchini-zymv-fruits-leaves.jpg"}];
  var a=document.getElementById('dotd-link'), nm=document.getElementById('dotd-name'),
      im=document.getElementById('dotd-img'), blk=document.getElementById('dayblk'),
      bd=document.getElementById('dotd-body');
  if(!LIST.length) return;
  var d=new Date();
  var day=Math.floor(Date.UTC(d.getFullYear(),d.getMonth(),d.getDate())/86400000);
  var it=LIST[((day%LIST.length)+LIST.length)%LIST.length];
  if(a){ a.setAttribute('href',it.u); a.setAttribute('title','مرض النهارده: '+it.n); }
  if(blk){ blk.setAttribute('title','مرض النهارده: '+it.n+' — من مكتبة أجروتك'); blk.classList.add('rdy'); }
  if(nm) nm.textContent=it.n;
  if(im&&it.i){ im.setAttribute('src',it.i); im.setAttribute('alt',it.n); }
  /* الأعراض بتتحمّل من صفحة المرض نفسها أول مرة المستخدم يفتح البلوك */
  var loaded=false;
  function fill(){
    if(loaded||!bd) return; loaded=true;
    fetch(it.u).then(function(r){ return r.text(); }).then(function(html){
      var doc=new DOMParser().parseFromString(html,'text/html');
      var h=null, hs=doc.querySelectorAll('h2');
      for(var k=0;k<hs.length;k++){ if(hs[k].textContent.indexOf('الأعراض')>-1){ h=hs[k]; break; } }
      var txt='';
      if(h){ var p=h.nextElementSibling; if(p) txt=(p.textContent||'').replace(/\s+/g,' ').trim(); }
      if(!txt){ if(bd.querySelector('.ld')) bd.querySelector('.ld').textContent='الأعراض موجودة في صفحة المرض'; return; }
      var p2=document.createElement('p'); p2.textContent=txt.slice(0,320)+(txt.length>320?'…':'');
      var ld=bd.querySelector('.ld'); if(ld) ld.replaceWith(p2); else bd.insertBefore(p2,bd.firstChild);
    }).catch(function(){ if(bd.querySelector('.ld')) bd.querySelector('.ld').textContent='الأعراض موجودة في صفحة المرض'; });
  }
  if(blk){ blk.addEventListener('toggle',function(){ if(blk.open) fill(); }); if(blk.open) fill(); }
})();

/* إغلاق منيو «مجموعة كيميائية» لما تدوس برّه */
(function(){
  document.addEventListener('click',function(e){
    var g=document.querySelector('.hd-v3 .hd-grp');
    if(g&&g.open&&!g.contains(e.target)) g.open=false;
  });
})();

;
/* js/hd-stuck.js */
/* هيدر أجروتك: يقيس ارتفاعه الفعلي، يخلي الشفاف معتم مع الاسكرول، ويظبط الصفحات ذات الهيرو الفاتح */
(function(){
  var top=document.querySelector('.shell-top'); if(!top) return;
  function measure(){
    var h=Math.round(top.getBoundingClientRect().height);
    if(h>0) document.documentElement.style.setProperty('--hd-h', h+'px');
  }
  function upd(){ if(window.scrollY>40) top.classList.add('is-stuck'); else top.classList.remove('is-stuck'); }
  /* صفحات الهيرو الفاتح (page-hero) من غير صورة: الهيدر يبقى على شريط غامق */
  if(document.querySelector('.page-hero') && !document.querySelector('.ph-hero') && !document.querySelector('.t-hero')) document.body.classList.add('hd-dark');
  measure(); upd();
  window.addEventListener('scroll',upd,{passive:true});
  window.addEventListener('resize',measure);
  window.addEventListener('load',measure);
})();

;
/* js/agro-chat.js */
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

;
/* js/mnav.js */
/* mnav: منيو الموبايل — الهيدر القديم (nv3) كان ٣ صفوف ناف بار = ٣٦٠px على الموبايل.
   الزرار بيفتح قائمة كاملة بنفس ألوان الموقع، وكل الأقسام تفضل متاحة. 2026-12-20 */
(function(){
  if(window.__agroMnav) return; window.__agroMnav=1;
  var MQ='(max-width:860px)';
  var nav=document.querySelector('.nv3');
  if(!nav) return;
  var host=document.querySelector('.shell-top')||nav.closest('header')||nav.parentElement;
  var top=host.querySelector('.hd-top')||host.querySelector('.hd')||null;

  var css=''
  +'@media (max-width:860px){'
  +'body.mn-ready .nv3{display:none !important}'
  +'body.mn-ready .hd-cta{display:none !important}'
  +'body.mn-ready .hd-under{display:none !important}'
  +'body.mn-open{overflow:hidden !important}'
  +'body.mn-open .nv3{display:block !important;position:fixed;inset:0;top:0;z-index:9998;'
  +'background:#0b2e22;color:#EAF2E1;overflow-y:auto;direction:rtl;text-align:right;'
  +'padding:18px 14px 130px;box-sizing:border-box;font-family:inherit}'
  +'body.mn-open .nv3-r{display:block !important}'
  +'body.mn-open .nv3 a{display:block !important;padding:13px 12px !important;margin:0 !important;'
  +'color:#EAF2E1 !important;font-size:15px !important;font-weight:800 !important;line-height:1.5 !important;'
  +'border:0 !important;border-bottom:1px solid rgba(255,255,255,.12) !important;border-radius:0 !important;'
  +'background:transparent !important;text-decoration:none !important;white-space:normal !important}'
  +'body.mn-open .nv3 a.on{color:#f4e4b6 !important;box-shadow:inset -3px 0 0 #c8a24a}'
  +'body.mn-open .hd-cta{display:inline-flex !important;position:fixed;z-index:9999;'
  +'inset-inline:16px;bottom:18px;justify-content:center;margin:0 !important}'
  +'body.mn-open .hd-under{display:flex !important;position:fixed;z-index:9999;'
  +'inset-inline:16px;bottom:74px;gap:6px;justify-content:center;flex-wrap:wrap;margin:0 !important}'
  +'body.mn-ready .hd-brand img{width:32px !important;height:32px !important}'  +'body.mn-ready .hd-brand b{font-size:15px !important;line-height:1.15 !important}'  +'body.mn-ready .hd-brand i{font-size:8px !important}'  +'body.mn-ready .hd-wx{padding:3px 7px !important;min-width:0 !important;gap:3px !important}'  +'body.mn-ready .hd-wx .c{display:none !important}'  +'body.mn-ready .hd-wx b{font-size:13px !important}'  +'body.mn-ready .agback{padding:0 6px !important;font-size:12px !important}'  +'#mn-btn{display:none;flex:0 0 38px;width:38px;height:38px;border-radius:50%;'
  +'border:1px solid #E3E7DA;background:#fff;color:#0b2e22;align-items:center;justify-content:center;'
  +'cursor:pointer;padding:0;margin-inline-end:6px}'
  +'body.mn-ready #mn-btn{display:inline-flex}'
  +'#mn-x{display:none}'
  +'body.mn-open #mn-x{display:grid;place-items:center;position:fixed;top:10px;left:10px;z-index:9999;'
  +'width:38px;height:38px;border-radius:12px;border:0;background:rgba(255,255,255,.16);color:#fff;'
  +'font-size:22px;line-height:1;cursor:pointer;padding:0}'
  +'}';
  var st=document.createElement('style'); st.id='mn-css'; st.textContent=css;
  (document.head||document.documentElement).appendChild(st);

  var btn=document.createElement('button');
  btn.id='mn-btn'; btn.type='button'; btn.setAttribute('aria-label','القائمة'); btn.setAttribute('aria-expanded','false');
  btn.innerHTML='<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M4 7h16M4 12h16M4 17h16"/></svg>';
  var x=document.createElement('button');
  x.id='mn-x'; x.type='button'; x.setAttribute('aria-label','إغلاق القائمة'); x.innerHTML='&times;';

  function close(){ document.body.classList.remove('mn-open'); btn.setAttribute('aria-expanded','false'); }
  function open(){ document.body.classList.add('mn-open'); btn.setAttribute('aria-expanded','true'); }

  function setup(){
    if(!window.matchMedia(MQ).matches){
      document.body.classList.remove('mn-ready'); document.body.classList.remove('mn-open');
      if(btn.parentNode) btn.parentNode.removeChild(btn);
      if(x.parentNode) x.parentNode.removeChild(x);
      return;
    }
    document.body.classList.add('mn-ready');
    if(!btn.parentNode){ if(top) top.appendChild(btn); else nav.parentNode.appendChild(btn); }
    if(!x.parentNode) nav.appendChild(x);
  }

  btn.addEventListener('click', function(){ if(document.body.classList.contains('mn-open')) close(); else open(); });
  x.addEventListener('click', close);
  nav.addEventListener('click', function(e){ if(e.target && e.target.closest && e.target.closest('a')) close(); });
  document.addEventListener('keydown', function(e){ if(e.key==='Escape') close(); });
  window.addEventListener('resize', function(){ setup(); });

  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded', setup); else setup();
})();

/* نشر تلقائي: التغييرات بتتنشر على Cloudflare Pages من الـworkflow (deploy-pages.yml) — 2026-12-20 */

/* CI check: النشر على Cloudflare Pages فقط — 2026-12-20 */

;
/* js/hdr-order.js */
/* hdr-order: ترتيب موحّد للهيدر في كل أنواع الهيدر بالموقع (2026-12-20، تعديل كريم)
   من اليمين للشمال: اللوجو · بادج الحرارة · الكاميرا ·  | وزرار «رجوع» جنب خانة البحث. */
(function(){
  if(window.__agroHdrOrder) return; window.__agroHdrOrder=1;
  function run(){
    var h=document.querySelector('header.hd,header.hd-v3,header.t-head')||document.querySelector('header');
    if(!h) return;
    var top=h.querySelector('.hd-top')||h.querySelector('.row')||h.querySelector('.w');
    var brand=top&&top.querySelector('.hd-brand,.brand,.t-brand');
    var wx=top&&top.querySelector('#wx-chip,.hd-wx');
    var cam=top&&top.querySelector('.hd-ic,a[href^="camera.html"]');
    var burger=document.getElementById('mn-btn');
    if(top){
      [brand,wx,cam].forEach(function(el){ if(el&&el.parentNode!==top) top.appendChild(el); });
      if(brand) top.insertBefore(brand, top.firstElementChild);
      if(burger&&burger.parentNode!==top) top.appendChild(burger);
      else if(burger&&top.lastElementChild!==burger) top.appendChild(burger);
    }
    var back=h.querySelector('.agback')||document.querySelector('.agback');
    var srch=h.querySelector('.hd-search')||h.querySelector('form[role="search"]')||document.querySelector('.srch form')||document.querySelector('form[role="search"]');
    if(back&&srch&&srch.parentNode&&(back.parentNode!==srch.parentNode||back.nextElementSibling!==srch)){
      srch.parentNode.insertBefore(back, srch);
    }
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',run); else run();
  setTimeout(run,350); setTimeout(run,1100); setTimeout(run,2200);
})();

;
/* js/hit.js */
/* عدّاد الزوار — بيبعت زيارة واحدة لكل صفحة في الجلسة (بدون كوكيز) */
(function(){
  try{
    if(location.protocol!=='https:'&&location.hostname!=='localhost') return;
    var KEY='ag-hit';
    var p=location.pathname.split('/').pop()||'index.html';
    var seen={};
    try{ seen=JSON.parse(sessionStorage.getItem(KEY)||'{}'); }catch(e){}
    if(seen[p]) return;
    seen[p]=1;
    try{ sessionStorage.setItem(KEY,JSON.stringify(seen)); }catch(e){}
    var body=JSON.stringify({p:p});
    if(navigator.sendBeacon){
      try{ navigator.sendBeacon('/api/hit', new Blob([body],{type:'application/json'})); return; }catch(e){}
    }
    fetch('/api/hit',{method:'POST',headers:{'content-type':'application/json'},body:body,keepalive:true}).catch(function(){});
  }catch(e){}
})();

;
/* js/hg-mini.js */
/* شرايط الهيدر الصغيرة: رجوع + كاميرا (شخّص نباتك) + درجة الحرارة */
(function(){
  if(window.__hgMini) return; window.__hgMini=1;
  var IC={
    back:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 5l7 7-7 7"/></svg>',
    cam:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M4 8h3l1.5-2h7L17 8h3a1 1 0 0 1 1 1v9a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V9a1 1 0 0 1 1-1z"/><circle cx="12" cy="13" r="3.4"/></svg>',
    wa:'<svg viewBox="0 0 175.216 175.552" preserveAspectRatio="xMidYMid meet" aria-hidden="true"><defs><linearGradient id="agWaG" x1="85.915" x2="86.535" y1="32.567" y2="137.092" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#57d163"/><stop offset="1" stop-color="#23b33a"/></linearGradient></defs><path fill="url(#agWaG)" d="M87.184 25.227c-33.733 0-61.166 27.423-61.178 61.13a60.98 60.98 0 0 0 9.349 32.535l1.455 2.313-6.179 22.558 23.146-6.069 2.235 1.324c9.387 5.571 20.15 8.517 31.126 8.523h.023c33.707 0 61.14-27.426 61.153-61.135a60.75 60.75 0 0 0-17.895-43.251 60.75 60.75 0 0 0-43.235-17.928z"/><path fill="#fff" fill-rule="evenodd" d="M68.772 55.603c-1.378-3.061-2.828-3.123-4.137-3.176l-3.524-.043c-1.226 0-3.218.46-4.902 2.3s-6.435 6.287-6.435 15.332 6.588 17.785 7.506 19.013 12.718 20.381 31.405 27.75c15.529 6.124 18.689 4.906 22.061 4.6s10.877-4.447 12.408-8.74 1.532-7.971 1.073-8.74-1.685-1.226-3.525-2.146-10.877-5.367-12.562-5.981-2.91-.919-4.137.921-4.746 5.979-5.819 7.206-2.144 1.381-3.984.462-7.76-2.861-14.784-9.124c-5.465-4.873-9.154-10.891-10.228-12.73s-.114-2.835.808-3.751c.825-.824 1.838-2.147 2.759-3.22s1.224-1.84 1.836-3.065.307-2.301-.153-3.22-4.032-10.011-5.666-13.647"/></svg>',
    ai:'<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="#0E4A33" d="M10.9 1.3 13.35 7.05 19.1 9.5 13.35 11.95 10.9 17.7 8.45 11.95 2.7 9.5 8.45 7.05z"/><path fill="#C08A1E" d="M18.5 13.3l1.15 2.85 2.85 1.15-2.85 1.15-1.15 2.85-1.15-2.85L14.5 17.3l2.85-1.15z"/><path fill="#C08A1E" d="M5.1 14.7l.8 1.95 1.95.8-1.95.8-.8 1.95-.8-1.95-1.95-.8 1.95-.8z"/></svg>',
  };
  var CSS='.hg-mini{width:40px;height:40px;border-radius:12px;display:inline-flex;align-items:center;justify-content:center;'
    +'background:rgba(255,255,255,.72);border:1px solid rgba(20,60,40,.20);color:#1B3B26;text-decoration:none;font-family:inherit;'
    +'font-size:12.5px;font-weight:900;flex:0 0 auto;line-height:1}'
    +'.hg-mini svg{width:18px;height:18px}'
    +'.hg-mini.hg-temp{width:auto;min-width:46px;padding:0 8px;font-size:12px}'
    +'@media(max-width:1120px){.hg-mini{width:34px;height:34px;border-radius:10px}.hg-mini svg{width:16px;height:16px}'
    +'.hg-mini.hg-temp{min-width:42px;padding:0 6px;font-size:11px}}'
    +'@media(max-width:420px){.hg-mini{width:29px;height:29px;border-radius:9px}.hg-mini svg{width:14px;height:14px}.hg-mini.hg-temp{min-width:34px;padding:0 4px;font-size:10px}.hg-tools{gap:4px!important}}'
    /* واتساب والمساعد جوّه مجموعة المنيو/الكاميرا/الحرارة — بين الكاميرا والحرارة */
    +'body header.hg .hg-wa{order:7!important}body header.hg .hg-ai{order:7!important}';
  function add(){
    var t=document.querySelector('header.hg .hg-tools'); if(!t||t.querySelector('.hg-mini')) return;
    var st=document.createElement('style'); st.textContent=CSS; document.head.appendChild(st);
    var here=(location.pathname.split('/').pop()||'index.html').toLowerCase();
    var frag=document.createDocumentFragment();
    /* الرئيسية من غير زرار رجوع — الزرار ثابت في باقي الصفحات */
    var _isHome=/(^|\/)(index\.html)?$/.test(location.pathname);
    if(!_isHome){
      var b=document.createElement('a'); b.className='hg-mini hg-back'; b.href='#';
      b.setAttribute('aria-label','رجوع'); b.title='رجوع'; b.innerHTML=IC.back;
      b.addEventListener('click',function(e){e.preventDefault(); if(history.length>1) history.back(); else location.href='index.html';});
      frag.appendChild(b);
    }
    var c=document.createElement('a'); c.className='hg-mini hg-cam'; c.href='diagnose.html';
    c.setAttribute('aria-label','شخّص نباتك'); c.title='شخّص نباتك'; c.innerHTML=IC.cam;
    frag.appendChild(c);
    var w=document.createElement('a'); w.className='hg-mini hg-temp'; w.href='weather.html';
    w.setAttribute('aria-label','درجة الحرارة الآن'); w.title='درجة الحرارة الآن'; w.textContent=''; w.style.display='none';
    frag.appendChild(w);
    /* واتساب + المساعد الذكي (كريم ٢٥ ديسمبر) */
    var wa=document.createElement('a'); wa.className='hg-mini hg-wa'; wa.href='https://wa.me/201101871185';
    wa.target='_blank'; wa.rel='noopener'; wa.setAttribute('aria-label','واتساب'); wa.title='واتساب'; wa.innerHTML=IC.wa;
    frag.appendChild(wa);
    var ai=document.createElement('a'); ai.className='hg-mini hg-ai'; ai.href='#';
    ai.setAttribute('aria-label','المساعد الذكي'); ai.title='المساعد الذكي'; ai.innerHTML=IC.ai;
    ai.addEventListener('click',function(e){e.preventDefault();
      var b=document.getElementById('ac-btn'); if(b){ b.click(); return; }
      if(window.__agroChatOpen){ window.__agroChatOpen(); return; }
      location.href='diagnose.html';});
    frag.appendChild(ai);
    /* نفس مقاس وشكل أيقونات الهيدر بالظبط */
    function syncMini(){
      var c=t.querySelector('.hg-cam'); if(!c) return;
      var cs=getComputedStyle(c);
      [wa,ai].forEach(function(e){
        e.style.setProperty('width',cs.width,'important');
        e.style.setProperty('height',cs.height,'important');
        e.style.setProperty('min-width',cs.width,'important');
        e.style.setProperty('border-radius',cs.borderRadius,'important');
        e.style.setProperty('background',cs.backgroundColor,'important');
        e.style.setProperty('border','1px solid '+cs.borderTopColor,'important');
        e.style.setProperty('color',cs.color,'important');
        e.style.setProperty('flex','0 0 auto','important');
      });
      var svg=c.querySelector('svg'); if(svg){var ss=getComputedStyle(svg);
        [wa,ai].forEach(function(e){var k=e.querySelector('svg'); if(k){k.style.setProperty('width',ss.width,'important');k.style.setProperty('height',ss.height,'important');}});}
    }
    syncMini(); window.addEventListener('resize',syncMini); setTimeout(syncMini,600);
    t.appendChild(frag);
    /* زرار الرجوع بينزل جنب شريط البحث على اليمين */
    var _card=document.querySelector('.ats-card'), _bk2=t.querySelector('.hg-back');
    if(_bk2){ _bk2.classList.add('ats-back'); var _w=document.querySelector('.ats-wrap'); if(_w){ _w.insertBefore(_bk2,_w.firstChild); } else if(_card){ _card.insertBefore(_bk2,_card.firstChild); } }
    /* زرار الرجوع جنب زرار البحث بالظبط */
    var _s=t.querySelector('.hg-ic[href*="search"]'), _b=t.querySelector('.hg-back');
    if(_s&&_b) t.insertBefore(_b,_s);
    /* حط واتساب والمساعد في نفس مجموعة المنيو والكاميرا والحرارة (شمال)، مش جنب اللوجو */
    try{
      var _tmp=t.querySelector('.hg-temp')||document.querySelector('header.hg .hg-temp');
      if(_tmp&&_tmp.parentElement){ var _par=_tmp.parentElement;
        _par.insertBefore(ai,_tmp.nextSibling); _par.insertBefore(wa,ai); }
      /* الترتيب المرئي في الهيدر بيجي من CSS order: نحطهم بين الكاميرا والحرارة */
      wa.style.setProperty('order','7.7','important');
      ai.style.setProperty('order','7.4','important');
    }catch(e){}
    var K='agrotech.mini.temp', TTL=30*60*1000;
    try{
      var raw=localStorage.getItem(K), o=raw?JSON.parse(raw):null;
      if(o && (Date.now()-o.t)<TTL && typeof o.v==='number'){ w.textContent=Math.round(o.v)+'°'; w.style.display=''; return; }
    }catch(e){}
    fetch('https://api.open-meteo.com/v1/forecast?latitude=31.20&longitude=29.92&current=temperature_2m&timezone=Africa%2FCairo')
      .then(function(r){return r.json()})
      .then(function(d){ var v=d&&d.current&&d.current.temperature_2m;
        if(typeof v==='number'){ w.textContent=Math.round(v)+'°'; w.style.display=''; try{localStorage.setItem(K,JSON.stringify({v:v,t:Date.now()}))}catch(e){} }
      }).catch(function(){});
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',add); else add();
})();
/* زرار الرجوع: يتنقل لصف البحث على اليمين (بعد ما الصف يتعمل) */
(function(){function place(){var c=document.querySelector('.ats-card'),w=document.querySelector('.ats-wrap'),b=document.querySelector('.hg-back');if(!b)return;b.classList.add('ats-back');if(w){if(w.contains(b))return;w.insertBefore(b,w.firstChild);return;}if(!c||c.contains(b))return;c.insertBefore(b,c.firstChild);}
[200,700,1500,2600,4000].forEach(function(t){setTimeout(place,t)});})();

/* شريط البحث: زجاج أبيض زي الهيدر — تثبيت ألوان النص بعد مسح التباين */
(function(){function fix(){var c=document.querySelector('.ats-card');if(!c)return;
 var _mob=window.innerWidth<=860;
 c.style.setProperty('background',_mob?'rgba(255,255,255,.28)':'rgba(255,255,255,.26)','important');
 c.style.setProperty('background-image',_mob
   ?'linear-gradient(112deg,rgba(255,255,255,.52) 0%,rgba(255,255,255,.24) 34%,rgba(255,255,255,.20) 62%,rgba(255,255,255,.44) 100%)'
   :'linear-gradient(112deg,rgba(255,255,255,.50) 0%,rgba(255,255,255,.22) 34%,rgba(255,255,255,.18) 62%,rgba(255,255,255,.42) 100%)','important');
 c.style.setProperty('border-color','rgba(255,255,255,.62)','important');
 c.style.setProperty('-webkit-backdrop-filter',_mob?'blur(26px) saturate(180%) contrast(1.04)':'blur(30px) saturate(180%) contrast(1.04)','important');
 c.style.setProperty('backdrop-filter',_mob?'blur(26px) saturate(180%) contrast(1.04)':'blur(30px) saturate(180%) contrast(1.04)','important');
 c.style.setProperty('box-shadow',_mob
   ?'0 20px 40px -22px rgba(6,32,22,.55),0 2px 8px -5px rgba(6,32,22,.22),inset 0 1px 0 rgba(255,255,255,.85)'
   :'0 26px 52px -26px rgba(6,32,22,.55),0 4px 10px -6px rgba(6,32,22,.20),inset 0 1px 0 rgba(255,255,255,.80),inset 0 -1px 0 rgba(255,255,255,.35)','important');
 var ic=c.querySelector('.ats-ic');
 if(ic){ic.style.setProperty('color','#0E4A33','important');ic.style.setProperty('-webkit-text-fill-color','#0E4A33','important');ic.style.setProperty('text-shadow','none','important');ic.style.setProperty('filter','none','important');}
 var inp=c.querySelector('#ats-q')||c.querySelector('input');
 if(inp){inp.style.setProperty('-webkit-appearance','none','important');inp.style.setProperty('appearance','none','important');inp.style.setProperty('box-shadow','none','important');inp.style.setProperty('-webkit-backdrop-filter','none','important');inp.style.setProperty('backdrop-filter','none','important');inp.style.setProperty('color','#fff','important');inp.style.setProperty('-webkit-text-fill-color','#fff','important');inp.style.setProperty('background','transparent','important');inp.style.setProperty('border','0','important');inp.style.setProperty('text-shadow','0 1px 2px rgba(0,0,0,.55),0 0 10px rgba(0,0,0,.30)','important');}
 var go=c.querySelector('.ats-go');
 if(go){go.style.setProperty('background','#F5720B','important');go.style.setProperty('background-image','linear-gradient(180deg,#FB811E 0%,#F5720B 55%,#E05F00 100%)','important');go.style.setProperty('color','#fff','important');go.style.setProperty('-webkit-text-fill-color','#fff','important');go.style.setProperty('font-weight','900','important');go.style.setProperty('border','1px solid rgba(255,255,255,.36)','important');go.style.setProperty('opacity','1','important');go.style.setProperty('text-shadow','0 1px 2px rgba(90,35,0,.35)','important');}
 var bk=document.querySelector('.ats-back');
 if(bk){bk.style.setProperty('background','rgba(255,255,255,.26)','important');bk.style.setProperty('border-color','rgba(255,255,255,.58)','important');
   var sv=bk.querySelector('svg')||bk.querySelector('path'); if(sv){sv.style.setProperty('stroke','#0B3A28','important');}}
}
[150,500,1200,2200,3600,5200].forEach(function(t){setTimeout(fix,t)});
window.addEventListener('scroll',function(){setTimeout(fix,60)},{passive:true});
/* صور مكسورة: بدل أيقونة الصورة المكسورة نحط ورقة محايدة — مفيش مربع مكسور يظهر للزائر */
(function(){
  var PH="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' fill='%23EAF1E2'/%3E%3Cpath d='M47 15C30 15 19 24 19 37c0 4 1 7 3 9 11 0 25-7 25-22 0-4 0-9 0-9Z' fill='none' stroke='%235b8a4a' stroke-width='2.6' stroke-linejoin='round'/%3E%3Cpath d='M22 45c3-8 9-15 18-19' fill='none' stroke='%235b8a4a' stroke-width='2.6' stroke-linecap='round'/%3E%3C/svg%3E";
  function fixImg(t){ if(!t||t.tagName!=='IMG'||t.__ph)return; t.__ph=1;
    t.removeAttribute('srcset'); t.src=PH; t.style.setProperty('object-fit','contain','important');
    t.setAttribute('data-ph','1'); t.alt=t.alt||''; }
  document.addEventListener('error',function(e){ var t=e.target; if(t&&t.tagName==='IMG') fixImg(t); },true);
  function sweep(){ var im=document.images; for(var i=0;i<im.length;i++){ var x=im[i]; if(x.complete&&x.naturalWidth===0&&x.currentSrc!==PH) fixImg(x); } }
  window.addEventListener('load',function(){setTimeout(sweep,1200)});
  [1500,4000,8000].forEach(function(t){setTimeout(sweep,t)});
})();
})();

;
/* js/fx-text.js */
/* fx-text: force readable text on glass and over photos — white on dark, dark on light */
(function(){
  function ap(sel,st){try{document.querySelectorAll(sel).forEach(function(el){for(var k in st)el.style.setProperty(k,st[k],'important');if(st.color)el.classList.add('fx-named')})}catch(e){}}
  function p(c){var m=c&&c.match(/rgba?\(([^)]+)\)/);if(!m)return null;var a=m[1].split(',').map(Number);return{r:a[0],g:a[1],b:a[2],a:a.length>3?a[3]:1}}
  function L(c){var f=function(v){v/=255;return v<=0.03928?v/12.92:Math.pow((v+0.055)/1.055,2.4)};return 0.2126*f(c.r)+0.7152*f(c.g)+0.0722*f(c.b)}
  function over(f,b){var a=f.a;return{r:f.r*a+b.r*(1-a),g:f.g*a+b.g*(1-a),b:f.b*a+b.b*(1-a),a:1}}
  function target(sel,bg,fg,bd){ap(sel,{'background':bg,'color':fg,'border-color':bd})}
  function inject(){
    if(document.getElementById('fx-css'))return;
    var st=document.createElement('style');st.id='fx-css';
    st.textContent=[
      'input::placeholder,textarea::placeholder{color:#fff!important;-webkit-text-fill-color:#fff!important;opacity:1!important;font-weight:600!important}',
      'input[type=text],input[type=number],input[type=search]:not(#ats-q),input[type=date],input[type=email],textarea,select{background:rgba(6,26,19,.14)!important;color:#fff!important;border:1px solid rgba(255,255,255,.34)!important;font-weight:600!important}',
      '#ats-q,#ats-q:focus{background:transparent!important;background-color:transparent!important;border:0!important;box-shadow:none!important;color:#fff!important;-webkit-text-fill-color:#fff!important;font-weight:700!important;text-shadow:0 1px 2px rgba(0,0,0,.55),0 0 10px rgba(0,0,0,.30)!important}',
      'select option{background:#0b2e22!important;color:#fff!important}',
      '.fx-ph{color:#fff!important;-webkit-text-fill-color:#fff!important;text-shadow:0 1px 2px rgba(0,0,0,.92),0 2px 14px rgba(0,0,0,.75)!important}',
      '.fx-ph.fx-ph-p{font-size:15.5px!important;line-height:1.95!important;font-weight:600!important}',
      '.fx-ph.fx-ph-h{font-size:23px!important;line-height:1.55!important;font-weight:900!important}',
      '.fx-ph.fx-ph-s{font-size:13.5px!important;line-height:1.85!important;font-weight:600!important}',
      '#amrad-teaser a{background:rgba(6,26,19,.14)!important;border-color:rgba(255,255,255,.26)!important}',
      /* توحيد لون النص فوق الأسطح الفاتحة اللي جاية من CSS الصفحات نفسها
         (كروت اختيار المحصول في amrad، وملاحظات الجداول في صفحات المحاصيل) */
      '#am-nav .nv-b,#am-nav .nv-b .nm,#am-nav .nv-b .ct{color:#fff!important;-webkit-text-fill-color:#fff!important}',
      '#am-nav .nv-b{background:rgba(6,26,19,.14)!important;border:1.5px solid rgba(255,255,255,.22)!important}',
      '#am-nav .nv-b .ct{background:rgba(255,255,255,.14)!important}',
      '#am-nav .nv-crumbs button{background:rgba(255,255,255,.10)!important;color:#fff!important;border:1px solid rgba(255,255,255,.22)!important}',
      '#am-nav .nv-crumbs,#am-nav .nv-crumbs b{color:#fff!important}',
      '#am-nav .nv-crumbs span.sep{color:rgba(255,255,255,.55)!important}',
      '#am-nav .nv-back{background:rgba(255,255,255,.10)!important;color:#fff!important;border-color:rgba(255,255,255,.22)!important}',
      '#am-nav .nv-title{color:#fff!important}',
      '#am-nav .nv-note{color:rgba(255,255,255,.72)!important}',
      '.am-note,.am-note *{color:#e8f2ea!important;-webkit-text-fill-color:#e8f2ea!important;text-shadow:none!important}',
      '#am-nav .nv-back{max-width:100%!important;box-sizing:border-box!important;white-space:nowrap!important}',
      /* زرار «رجوع» كان بيتغطى بفقاعة الشات الثابتة (تداخل ٥٦×٤٦px) */
      '#am-nav .nv-back{display:flex!important;width:max-content!important;margin-right:auto!important;margin-left:0!important;position:relative!important;z-index:9500!important}',
      '#am-nav{overflow:visible!important}',
      'a[style*="F4E4B6"],a[style*="f4e4b6"],a[style*="f4e4b6" i],a[style*="F4E4B6" i]{background:#F4E4B6!important;color:#0B2E22!important;-webkit-text-fill-color:#0B2E22!important;border-color:#C8A24A!important}',
      '.chip.g,.chip.o,.chip.d,.chip.h,.chip.n{background:rgba(6,26,19,.14)!important;color:#fff!important;-webkit-text-fill-color:#fff!important;border-color:rgba(255,255,255,.26)!important}',
      '.hg-temp,.hg-temp *,.hg-mini{color:#0b2e22!important;-webkit-text-fill-color:#0b2e22!important}',
      /* شارات الإحصائيات: خلفية أغمق شوية + نص أبيض (التباين كان ٢.٣٦ على البرتقالي) */
      '.badge{background-color:#B85E1E!important}',
      '.badge.g{background-color:#47692F!important}',
      '.badge,.badge *{color:#fff!important;-webkit-text-fill-color:#fff!important}',
      'bdi.n,.stat bdi,.stat-n{color:#fff!important;-webkit-text-fill-color:#fff!important;text-shadow:none!important}',
      /* كارت «مرض النهارده» في guide و book2026: النص أبيض على خلفية بيضا (تباين ١) */
      'body .hd-dayblk,body .hd-dayblk>summary,body .hd-dayblk .bd,body #dotd-body,body #dayblk .bd,body #dotd-body>summary{background:rgba(6,26,19,.55)!important}',
      '.hd-dayblk .bd *,#dotd-body *,#dotd-name{color:#eaf3ec!important;-webkit-text-fill-color:#eaf3ec!important}',
      '#amrad-teaser a b,#amrad-teaser a span:not([style*="c8a24a"]){color:#fff!important;-webkit-text-fill-color:#fff!important}',
      'p,li{font-size:max(15.5px,1em)!important;line-height:1.9!important}',
      'small,.meta,.ph-kick{font-size:max(13.5px,1em)!important;line-height:1.8!important}',
      'p:not(.btn):not(.gold),li:not(.btn),td:not(.gold),th{text-shadow:0 1px 2px rgba(0,0,0,.85),0 2px 10px rgba(0,0,0,.55)!important}',
      '.fx-ps p,.fx-ps li,.fx-ps .lead,.fx-ps .ph-lead,.fx-ps .ph-kick,.fx-ps h1,.fx-ps h2,.fx-ps h3,.fx-ps h4,.fx-ps small,.fx-ps em{color:#fff!important;-webkit-text-fill-color:#fff!important;text-shadow:0 1px 2px rgba(0,0,0,.92),0 2px 12px rgba(0,0,0,.7)!important}',
      '.fx-ps .lead,.fx-ps .ph-lead,.fx-ps .hero-sub{font-size:16px!important;line-height:1.95!important;font-weight:600!important}',
      '.fx-ps h2{font-size:23px!important;line-height:1.55!important;font-weight:900!important}',
      '.fx-ps .ph-kick{font-size:13px!important;font-weight:800!important;letter-spacing:.04em!important}',
      '.fx-ps small,.fx-ps .meta{font-size:13.5px!important;line-height:1.85!important;font-weight:600!important}'
    ].join('\n');
    (document.body||document.head||document.documentElement).appendChild(st);
  }
  function named(){
    var dark='rgba(0,0,0,.32)', lite='rgba(255,255,255,.94)', bd='rgba(255,255,255,.30)';
    /* أزرار الأقسام: شفافة، والمختار بحد دهبي */
    target('.pl','transparent','#fff','rgba(255,255,255,.5)');
    target('.pl.on','rgba(255,255,255,.07)','#fff','#C8A24A');
    Array.prototype.forEach.call(document.querySelectorAll('.pl'),function(el){
      el.style.setProperty('background','transparent','important');
      el.style.setProperty('-webkit-backdrop-filter','blur(6px)','important');
      el.style.setProperty('backdrop-filter','blur(6px)','important');
      el.style.setProperty('box-shadow','none','important');
      el.style.setProperty('text-shadow','0 1px 3px rgba(0,0,0,.55)','important');
    });
    Array.prototype.forEach.call(document.querySelectorAll('.pl.on'),function(el){
      el.style.setProperty('background','rgba(255,255,255,.07)','important');
      el.style.setProperty('border-color','#C8A24A','important');
      el.style.setProperty('border-width','1.5px','important');
    });
    /* أشرطة البحث: شفافة */
    Array.prototype.forEach.call(document.querySelectorAll('.csearch,.page-search,.qsearch,.dsearch,.lib-search'),function(el){
      el.style.setProperty('background','transparent','important');
      el.style.setProperty('border-color','rgba(255,255,255,.40)','important');
      el.style.setProperty('-webkit-backdrop-filter','blur(10px)','important');
      el.style.setProperty('backdrop-filter','blur(10px)','important');
    });
    /* شريط البحث تحت الهيدر: نفس زجاج الهيدر الأبيض (مش غامق) */
    Array.prototype.forEach.call(document.querySelectorAll('.ats-card'),function(el){
      var _mob=window.innerWidth<=860;
      el.style.setProperty('background',_mob?'rgba(255,255,255,.28)':'rgba(255,255,255,.26)','important');
      el.style.setProperty('background-image',_mob
        ?'linear-gradient(112deg,rgba(255,255,255,.52) 0%,rgba(255,255,255,.24) 34%,rgba(255,255,255,.20) 62%,rgba(255,255,255,.44) 100%)'
        :'linear-gradient(112deg,rgba(255,255,255,.50) 0%,rgba(255,255,255,.22) 34%,rgba(255,255,255,.18) 62%,rgba(255,255,255,.42) 100%)','important');
      el.style.setProperty('border-color','rgba(255,255,255,.62)','important');
      el.style.setProperty('-webkit-backdrop-filter',_mob?'blur(26px) saturate(180%) contrast(1.04)':'blur(30px) saturate(180%) contrast(1.04)','important');
      el.style.setProperty('backdrop-filter',_mob?'blur(26px) saturate(180%) contrast(1.04)':'blur(30px) saturate(180%) contrast(1.04)','important');
      el.style.setProperty('box-shadow',_mob
        ?'0 20px 40px -22px rgba(6,32,22,.55),0 2px 8px -5px rgba(6,32,22,.22),inset 0 1px 0 rgba(255,255,255,.85)'
        :'0 26px 52px -26px rgba(6,32,22,.55),0 4px 10px -6px rgba(6,32,22,.20),inset 0 1px 0 rgba(255,255,255,.80),inset 0 -1px 0 rgba(255,255,255,.35)','important');
    });
    target('.gal-chip',dark,'#fff',bd); target('.gal-chip.on',lite,'#0b2e22','#fff');
    target('.gal-card',dark,'#fff','rgba(255,255,255,.22)');
    ap('.gal-card b,.gal-card span,.gal-card .t,.gal-card .t b,.gal-card .t span',{'color':'#fff'});
    ap('.gal-chip i',{'color':'rgba(255,255,255,.88)'});
    ap('.gal-chip.on i',{'color':'#20463a'});
    ap('#g-count,.ct-t i,.ct-sum i,.ct-t span i,.ct-sub,.ct-meta,.sl-meta',{'color':'#fff','opacity':'1','-webkit-text-fill-color':'#fff'});
    ap('#g-q',{'background':'rgba(6,26,19,.14)','color':'#fff','border-color':'rgba(255,255,255,.34)'});
    target('select',dark,'#fff',bd); ap('option',{'background':'#0b2e22','color':'#fff'});
    target('.allsec-btn,.secbtn,.tab,.tabs a,.tabs button',dark,'#fff',bd);
    ap('.g5nav-a,.g5nav a,.g5nav-a *',{'color':'#fff'});
    target('.chip.g,.chip.o,.chip.d,.chip.h,.chip.n',dark,'#fff',bd);
    ap('.btn-gold,.btn.btn-gold',{'background':'rgba(255,255,255,.94)','color':'#3a2c00','border-color':'#fff'});
    /* light-gold text/chips: dark text only when the surface itself is light */
    var D0={r:34,g:58,b:46,a:1};
    Array.prototype.forEach.call(document.querySelectorAll('a[style*="F4E4B6"],a[style*="f4e4b6"],span[style*="C8A24A"],span[style*="c8a24a"],a[style*="C8A24A"],a[style*="c8a24a"],b[style*="C8A24A"]'),function(el){
      var b=p(getComputedStyle(el).backgroundColor);
      var eff=b&&b.a>0.06?L(over(b,D0)):0;      /* لون الخلفية الفعلي بعد أي تجاوز */
      var c=(eff>0.42)?'#0b2e22':'#fff';
      el.style.setProperty('color',c,'important');
      el.style.setProperty('-webkit-text-fill-color',c,'important');
      if(eff<=0.42){                            /* الخلفية الفاتحة بتتشال بقاعدة عامة → نص أبيض */
        el.style.setProperty('text-shadow','0 1px 3px rgba(0,0,0,.7)','important');
      }
      el.classList.add('fx-named');
    });
  }
  function hardFix(){
    /* زرار فهرس الأمراض الدهبي: الصفحة بتلغي خلفيته، فبنخليه شريحة غامقة ونصه أبيض */
    Array.prototype.forEach.call(document.querySelectorAll('a[href*="amrad-index"]'),function(el){
      el.style.setProperty('background','rgba(6,26,19,.14)','important');
      el.style.setProperty('background-color','rgba(6,26,19,.14)','important');
      el.style.setProperty('color','#ffffff','important');
      el.style.setProperty('-webkit-text-fill-color','#ffffff','important');
      el.style.setProperty('border-color','#C8A24A','important');
      el.style.setProperty('text-shadow','0 1px 3px rgba(0,0,0,.7)','important');
    });

  }
  function sweep(){
    var D={r:34,g:58,b:46,a:1};
    Array.prototype.forEach.call(document.querySelectorAll('body *'),function(el){
      if(el.closest('.hd,#hdr,header,.fx-skip'))return;
      var t=Array.prototype.filter.call(el.childNodes,function(n){return n.nodeType===3&&n.textContent.trim()}).map(function(n){return n.textContent.trim()}).join(' ');
      if(!t)return;
      var r=el.getBoundingClientRect(); if(r.width<4||r.height<4)return;
      var cs=getComputedStyle(el); if(cs.visibility==='hidden'||parseFloat(cs.opacity)<0.15)return;
      var col=p(cs.color); if(!col)return;
      var bg=D,n=el,surfA=0;
      while(n&&n!==document.documentElement){var b=p(getComputedStyle(n).backgroundColor); if(b&&b.a>0.06){bg=over(b,bg);surfA=b.a;break} n=n.parentElement}
      var fg=over(col,bg),l1=L(fg),l2=L(bg);
      var ratio=(Math.max(l1,l2)+0.05)/(Math.min(l1,l2)+0.05);
      var own=p(cs.backgroundColor);
      if(own&&own.a>0.8&&L(own)>0.45){el.style.setProperty('color','#0b2e22','important');el.style.setProperty('-webkit-text-fill-color','#0b2e22','important');return}
      if(el.closest('.fx-named'))return;
      var mx=Math.max(col.r,col.g,col.b),mn=Math.min(col.r,col.g,col.b);
      var grey=(mx-mn)<34, midL=(l1>0.28&&l1<0.98);
      if(grey&&midL&&l2<0.45){el.style.setProperty('color','#fff','important');el.style.setProperty('-webkit-text-fill-color','#fff','important');return}
      if(ratio<3.0||parseFloat(cs.opacity)<0.85){var lightbg=(l2>0.45&&surfA>0.8);var c=lightbg?'#0b2e22':'#fff';el.style.setProperty('color',c,'important');el.style.setProperty('-webkit-text-fill-color',c,'important');if(parseFloat(cs.opacity)<0.85)el.style.setProperty('opacity','1','important')}
    });
  }
  function photo(){
    /* text with no glass behind it sits on the page photo: white + shadow + bigger */
    Array.prototype.forEach.call(document.querySelectorAll('p,li,small,span,div,h1,h2,h3,h4,figcaption,em,td,th'),function(el){
      if(el.closest('.hd,#hdr,header,.fx-skip,.ct-row,.gal-card,.card,.lnk,.pg-card,.ct-body'))return;
      var t=Array.prototype.filter.call(el.childNodes,function(n){return n.nodeType===3&&n.textContent.trim().length>12}).map(function(n){return n.textContent.trim()}).join(' ');
      if(!t)return;
      var r=el.getBoundingClientRect(); if(r.width<40||r.height<8)return;
      var cs=getComputedStyle(el); if(cs.visibility==='hidden'||parseFloat(cs.opacity)<0.2)return;
      if(el.children.length>2)return;
      var glass=false,n=el;
      while(n&&n!==document.body&&n!==document.documentElement){
        var b=p(getComputedStyle(n).backgroundColor);
        if(b&&b.a>0.06){glass=true;break}
        n=n.parentElement;
      }
      if(glass)return;
      el.classList.add('fx-ph');
      var tag=el.tagName.toLowerCase();
      if(tag==='h1'||tag==='h2'||tag==='h3'||tag==='h4')el.classList.add('fx-ph-h');
      else if(tag==='p'||tag==='li')el.classList.add('fx-ph-p');
      else el.classList.add('fx-ph-s');
    });
  }
  function photoSections(){
    Array.prototype.forEach.call(document.querySelectorAll('section,header,div'),function(el){
      if(el.closest('.hd,#hdr,.fx-skip'))return;
      var bi=getComputedStyle(el).backgroundImage;
      if(!bi||bi==='none'||bi.indexOf('url(')===-1)return;
      el.classList.add('fx-ps');
    });
  }
  function big(){
    var darkbg='rgba(6,26,19,.14)';
    ap('.gal-card,.card,.lnk,.pg-card,.plan-row,.cal-prod,.am-tr,.faq-item,.step,.box,.sec,.thumb,.calc-card,.sl-row,.t-fold',{'background':darkbg,'border-color':'rgba(255,255,255,.22)'});
    ap('.ct-t b,.ct-t b *,.ct-sum b,.gal-card b,.gal-card .t b,.gb-ct',{'font-size':'17px','font-weight':'900','color':'#fff','line-height':'1.45','letter-spacing':'0'});
    ap('.ct-t i,.ct-sum i,.gal-card span,.gal-card .t span,.ct-sub,.ct-meta,.sl-meta',{'font-size':'14px','font-weight':'700','color':'#fff','line-height':'1.7','opacity':'1'});
    ap('.ct-body,.ct-body p,.ct-body li,.ct-f,.ct-f span',{'font-size':'14px','color':'#fff','line-height':'1.8'});
    ap('.ct-f b,.ct-body b,.ct-body h4,.ct-body h3',{'font-size':'14px','font-weight':'900','color':'#fff','line-height':'1.6'});
  }
  /* الهيدر الجديد (pill): بيدير نفسه من css/hdr-pill.css — كل تعديلات fx-text على الهيدر تتوقف */
  function pillHdr(){return !!document.querySelector('link[href*="hdr-pill.css"],link[href*="bundle-crop-2.css"]');}
  function surfaceText(){
    /* أي نص تباينه أقل من 3 مع الخلفية اللي وراه فعلاً: يتحول للأفتح أو الأغمق حسب الخلفية */
    var KEEPCARD='.fx-named,.fx-g30,.ct-row,.ct-rows,.gal-card,.card,.lnk,.pg-card,.step,.stp-step,.calc-card,.sl-row,.t-fold,.sec,.box,.thumb,.faq-item,.plan-row,.cal-prod,.am-tr';
    Array.prototype.forEach.call(document.querySelectorAll('section *, .pg *, .wrap *'),function(el){
      if(el.closest('header,.hd,.hg'))return;
      if(el.closest(KEEPCARD))return;
      var dt=Array.prototype.some.call(el.childNodes,function(n){return n.nodeType===3&&n.textContent.trim()});
      if(!dt)return;
      var cs=getComputedStyle(el); if(cs.visibility==='hidden'||parseFloat(cs.opacity)<0.2)return;
      var col=p(cs.color); if(!col||col.a<0.4)return;
      var n=el.parentElement,bg=null;
      while(n&&n!==document.documentElement){var b=p(getComputedStyle(n).backgroundColor); if(b&&b.a>0.8){bg=b;break} n=n.parentElement}
      if(!bg)return;
      var l1=L(col),l2=L(bg);
      var ratio=(Math.max(l1,l2)+0.05)/(Math.min(l1,l2)+0.05);
      if(ratio>=3)return;
      var c=l2>0.5?'#0b2e22':'#fff';
      el.style.setProperty('color',c,'important');
      el.style.setProperty('-webkit-text-fill-color',c,'important');
      el.style.setProperty('text-shadow','none','important');
    });
  }
  function glassAll(){
    /* مفيش كارت أبيض مصمت: كل سطح فاتح يبقى زجاج غامق والنص أبيض */
    var GLASS='rgba(6,26,19,.14)', BRD='rgba(255,255,255,.26)';
    Array.prototype.forEach.call(document.querySelectorAll('body *'),function(el){
      if(el.closest('header,.hd,.hg,#hg-drawer'))return;
      var tag=el.tagName;
      if(tag==='IMG'||tag==='SVG'||tag==='PATH')return;
      var cs=getComputedStyle(el);
      if(cs.display==='none'||cs.visibility==='hidden')return;
      if(el.checkVisibility&&!el.checkVisibility({checkOpacity:true,checkVisibilityCSS:true}))return;
      var b=p(cs.backgroundColor);
      if(!b||b.a<0.8||L(b)<0.45)return;
      var r=el.getBoundingClientRect();
      if(r.width<8||r.height<8)return;
      el.style.setProperty('background-color',GLASS,'important');
      el.style.setProperty('background-image','none','important');
      el.style.setProperty('border-color',BRD,'important');
      Array.prototype.forEach.call(el.querySelectorAll('*'),function(ch){
        var t=ch.tagName;
        if(t==='IMG'||t==='SVG'||t==='PATH')return;
        var cs2=getComputedStyle(ch);
        /* كل نص الكروت أبيض، والوصف/الأرقام الثانوية أبيض بشفافية 80% */
        var secondary=ch.matches('small,i,em,.ct,.sub,.meta,.ct-sub,.ct-meta')||parseFloat(cs2.fontSize)<13;
        ch.style.setProperty('color',secondary?'rgba(255,255,255,.82)':'#fff','important');
        ch.style.setProperty('-webkit-text-fill-color',secondary?'rgba(255,255,255,.82)':'#fff','important');
      });
    });
  }
  function proLinks(){
    /* بلوكات آخر الصفحة (النسخ الاحترافية + مكتبات الأمراض) تتشال وتنزل في قايمة المنيو */
    var navs=document.querySelectorAll('nav.pro-links');
    if(!navs.length)return;
    var groups=[];
    Array.prototype.forEach.call(navs,function(nav){
      Array.prototype.forEach.call(nav.querySelectorAll('.pro-links-in'),function(b){
        var t=b.querySelector('.pro-links-t');
        var links=[].slice.call(b.querySelectorAll('a')).map(function(a){return {t:a.textContent.trim(),h:a.getAttribute('href')};});
        if(links.length)groups.push({t:t?t.textContent.trim():'',links:links});
      });
      if(nav.parentNode)nav.parentNode.removeChild(nav);
    });
    var dr=document.querySelector('#hg-drawer .hg-dr-in');
    if(!dr||dr.querySelector('.hg-grp'))return;
    if(!document.getElementById('hg-grp-css')){
      var st=document.createElement('style'); st.id='hg-grp-css';
      st.textContent='.hg-grp{display:grid!important;gap:8px!important;margin:6px 0 2px!important;padding-top:8px!important;border-top:1px solid rgba(255,255,255,.14)!important}.hg-grp-t{display:block;font-size:11.5px;font-weight:800;color:#c8a24a;margin:4px 2px 6px}.hg-dr-in .hg-grp a{display:flex!important;align-items:center!important;justify-content:space-between!important;font-size:13.5px!important;padding:11px 14px!important;width:100%!important;box-sizing:border-box!important}';
      document.head.appendChild(st);
    }
    groups.forEach(function(g){
      var box=document.createElement('div'); box.className='hg-grp';
      if(g.t){var h=document.createElement('span'); h.className='hg-grp-t'; h.textContent=g.t; box.appendChild(h);}
      g.links.forEach(function(l){var a=document.createElement('a'); a.href=l.h; a.textContent=l.t; box.appendChild(a);});
      dr.appendChild(box);
    });
  }

  function pageBackdrop(){
    /* صورة حقل ثابتة ورا كل حاجة في الموقع، وأي حاوية غامقة مصمتة تبقى شفافة */
    if(!document.querySelector('.fx-bg')){
      var d=document.createElement('div'); d.className='fx-bg';
      d.style.cssText='position:fixed;inset:0;z-index:-2;pointer-events:none;background:linear-gradient(rgba(4,20,14,.16),rgba(4,20,14,.34)),url("images/heroes/wheat-opt.jpg") center/cover no-repeat';
      document.documentElement.style.setProperty('background','#04140e','important');
      document.body.appendChild(d);
    }
    var bs=getComputedStyle(document.body);
    var m=bs.backgroundColor.match(/[\d.]+/g);
    if(m&&m.length>=3){
      var lum=(0.2126*+m[0]+0.7152*+m[1]+0.0722*+m[2])/255;
      var a=m[3]!==undefined?parseFloat(m[3]):1;
      if(lum<0.3&&a>0.5)document.body.style.setProperty('background-color','transparent','important');
    }
    if(bs.backgroundImage&&bs.backgroundImage!=='none')document.body.style.setProperty('background-image','none','important');
    Array.prototype.forEach.call(document.querySelectorAll('main,section,.wrap,.w,.pg,.sec,.shell,.page,.content,.fx-ps,div'),function(el){
      if(el.closest('header,.hd,.hg,#hg-drawer,.hg-dr,footer,.ft,.fx-skip,.fx-bg'))return;
      var cs=getComputedStyle(el); var b=cs.backgroundColor;
      if(!b||b==='rgba(0, 0, 0, 0)'||/,\s*0\)$/.test(b))return;
      var q=el.getBoundingClientRect(); if(q.width<240||q.height<120)return;
      var mm=b.match(/[\d.]+/g); if(!mm||mm.length<3)return;
      var al=mm[3]!==undefined?parseFloat(mm[3]):1; if(al<0.85)return;
      var l=(0.2126*+mm[0]+0.7152*+mm[1]+0.0722*+mm[2])/255; if(l>0.28)return;
      el.style.setProperty('background-color','transparent','important');
      el.style.setProperty('background-image','none','important');
    });
  }
  function glassify(){
    /* أي عنصر بخلفية مصمتة (غامقة أو بيضا) وحجم كارت/زرار: يبقى زجاج شفاف */
    var skip='header,.hd,.hg,#hg-drawer,.hg-dr,.hg-burger,footer,.ft,.fx-skip,.fx-bg';
    Array.prototype.forEach.call(document.querySelectorAll('div,section,article,a,button,span,li,aside,figure,details,summary,form,input,td,th'),function(el){
      if(el.closest(skip))return;
      var cs=getComputedStyle(el);
      if(cs.display==='none'||cs.visibility==='hidden')return;
      var b=cs.backgroundColor; if(!b||b==='rgba(0, 0, 0, 0)'||b==='transparent')return;
      var m=b.match(/[\d.]+/g); if(!m||m.length<3)return;
      var a=m[3]!==undefined?parseFloat(m[3]):1; if(a<0.85)return;
      var q=el.getBoundingClientRect();
      if(q.width<70||q.width>1500||q.height<26||q.height>1400)return;
      var lum=(0.2126*+m[0]+0.7152*+m[1]+0.0722*+m[2])/255;
      var isDark=lum<0.34, isWhite=lum>0.82;
      if(!isDark&&!isWhite)return;
      var bg='rgba(6,26,19,.30)';
      el.style.setProperty('background-color',bg,'important');
      el.style.setProperty('background-image','none','important');
      el.style.setProperty('-webkit-backdrop-filter','blur(26px) saturate(1.3)','important');
      el.style.setProperty('backdrop-filter','blur(26px) saturate(1.3)','important');
      if(cs.borderTopWidth==='0px'||parseFloat(cs.borderTopWidth)<1)el.style.setProperty('border','1px solid rgba(255,255,255,.22)','important');
      else el.style.setProperty('border-color','rgba(255,255,255,.24)','important');
      if(el.tagName==='INPUT'||el.tagName==='TEXTAREA'){el.style.setProperty('color','#fff','important');}
    });
    /* نص أي كارت: أبيض صريح، والسطر الثانوي ٨٥٪ */
    Array.prototype.forEach.call(document.querySelectorAll('h1,h2,h3,h4,b,strong,p,span,i,em,li,small,label'),function(el){
      if(el.closest(skip))return;
      var hasText=false; for(var i=0;i<el.childNodes.length;i++){if(el.childNodes[i].nodeType===3&&el.childNodes[i].textContent.trim()){hasText=true;break}}
      if(!hasText)return;
      var cs=getComputedStyle(el); if(cs.display==='none')return;
      var c=cs.color.match(/[\d.]+/g); if(!c)return;
      var lum=(0.2126*+c[0]+0.7152*+c[1]+0.0722*+c[2])/255;
      var tag=el.tagName.toLowerCase();
      var isTitle=(tag==='h1'||tag==='h2'||tag==='h3'||tag==='h4'||tag==='b'||tag==='strong');
      if(isTitle){ if(lum<0.95){el.style.setProperty('color','#fff','important');el.style.setProperty('-webkit-text-fill-color','#fff','important');} }
      else { if(lum<0.7){el.style.setProperty('color','rgba(255,255,255,.85)','important');el.style.setProperty('-webkit-text-fill-color','rgba(255,255,255,.85)','important');} }
      el.style.setProperty('text-shadow','none','important');
    });
  }

  function footerFix(){
    /* الفوتر شفاف والنص أبيض */
    Array.prototype.forEach.call(document.querySelectorAll('footer,.ft,.foot'),function(f){
      f.style.setProperty('background','transparent','important');
      f.style.setProperty('background-image','none','important');
      Array.prototype.forEach.call(f.querySelectorAll('*'),function(e){
        var cs=getComputedStyle(e);
        if(cs.backgroundColor&&cs.backgroundColor!=='rgba(0, 0, 0, 0)')e.style.setProperty('background-color','transparent','important');
        var hasText=false; for(var i=0;i<e.childNodes.length;i++){if(e.childNodes[i].nodeType===3&&e.childNodes[i].textContent.trim()){hasText=true;break}}
        if(!hasText)return;
        var t=e.tagName.toLowerCase();
        var c=(t==='b'||t==='strong'||/^h[1-4]$/.test(t))?'#fff':'rgba(255,255,255,.85)';
        e.style.setProperty('color',c,'important');
        e.style.setProperty('-webkit-text-fill-color',c,'important');
      });
    });
    /* مفيش زرار أبيض مصمت */
    Array.prototype.forEach.call(document.querySelectorAll('a,button'),function(e){
      if(pillHdr()&&e.closest('header.hg'))return;
      var c=getComputedStyle(e).backgroundColor; var m=c.match(/[\d.]+/g);
      if(!m||m.length<3)return; var a=m[3]!==undefined?parseFloat(m[3]):1;
      var l=(0.2126*+m[0]+0.7152*+m[1]+0.0722*+m[2])/255;
      if(l>0.8&&a>0.6){e.style.setProperty('background-color','rgba(255,255,255,.06)','important');
        e.style.setProperty('border-color','rgba(255,255,255,.35)','important');}
    });
  }
  function headGlass(){
    if(pillHdr())return;
    /* الهيدر شفاف — البلور على الشريط الداخلي بس.
       مهم: ممنوع backdrop-filter على header نفسه لأنه بيحوّل أي عنصر fixed جواه
       (زي قايمة المنيو) لصندوق الهيدر فينهار طولها وتتلغي الضغطات. */
    Array.prototype.forEach.call(document.querySelectorAll('.hg,.hd,.hdr,header'),function(h){
      if(h.closest('#hg-drawer,.hg-dr'))return;
      h.style.setProperty('background','rgba(4,20,14,.08)','important');
      h.style.setProperty('-webkit-backdrop-filter','none','important');
      h.style.setProperty('backdrop-filter','none','important');
    });
    Array.prototype.forEach.call(document.querySelectorAll('.hg-bar,.hd-bar,.hd-in,.hdr-in'),function(h){
      if(h.closest('#hg-drawer,.hg-dr'))return;
      h.style.setProperty('background','rgba(4,20,14,.12)','important');
      h.style.setProperty('-webkit-backdrop-filter','blur(14px) saturate(1.2)','important');
      h.style.setProperty('backdrop-filter','blur(14px) saturate(1.2)','important');
    });
  }
  function stripBands(){
    /* شرايط الأقسام والبحث: الحاوية نفسها شفافة، الزجاج على العناصر بس */
    Array.prototype.forEach.call(document.querySelectorAll('.pills,.tools,.filters,.bar,.fbar,.tabs,.cats,.cat-bar'),function(e){
      e.style.setProperty('background','transparent','important');
      e.style.setProperty('background-color','transparent','important');
      e.style.setProperty('box-shadow','none','important');
    });
  }
  function headerFix(){
    /* المنيو مكان الكاميرا والكاميرا مكان المنيو */
    var cam=document.querySelector('.hg-cam'), menu=document.querySelector('.hg-menu');
    if(cam&&menu&&cam.parentElement&&cam.parentElement===menu.parentElement){
      if(menu.compareDocumentPosition(cam)&Node.DOCUMENT_POSITION_FOLLOWING){
        cam.parentElement.insertBefore(cam,menu);
      }
    }
    /* القايمة تتنقل تحت body عشان متتحبسش جوه الهيدر */
    var dr=document.querySelector('#hg-drawer,.hg-dr');
    if(dr&&dr.parentElement!==document.body)document.body.appendChild(dr);
    /* القايمة المفتوحة تغطي أي شريط بحث عائم */
    if(!document.getElementById('fx-dr-fix')){
      var s2=document.createElement('style'); s2.id='fx-dr-fix';
      s2.textContent='#hg-drawer,.hg-dr{position:fixed!important;inset:0!important;top:0!important;left:0!important;right:0!important;bottom:0!important;width:100vw!important;height:100vh!important;height:100dvh!important;overflow:auto!important;z-index:3000!important}#hg-drawer.open,.hg-dr.open{background:rgba(4,20,14,.42)!important;-webkit-backdrop-filter:blur(28px) saturate(1.3)!important;backdrop-filter:blur(28px) saturate(1.3)!important}body.fx-dr-open .page-search,body.fx-dr-open .csearch,body.fx-dr-open .qsearch,body.fx-dr-open .dsearch,body.fx-dr-open .lib-search,body.fx-dr-open .ats-card,body.fx-dr-open .ats-f{display:none!important}';
      document.head.appendChild(s2);
    }
    /* شريط صورة الهيدر (.hg-band) ديكور بس — كان واخد الضغطات فوق تبويبات التنقل */
    if(!document.getElementById('fx-nav-fix')){
      var s3=document.createElement('style'); s3.id='fx-nav-fix';
      s3.textContent='.hg-band,.hd-band{pointer-events:none!important;z-index:0!important}.hg-dirs,.hg-dirs a,.hg-nav,.hg-nav a{position:relative!important;z-index:5!important;pointer-events:auto!important}';
      document.head.appendChild(s3);
    }
    /* قفل شرائط البحث العائمة وقت فتح القايمة */
    (function(){
      function sync(){var d=document.querySelector('#hg-drawer');var open=d&&d.classList.contains('open');document.body.classList.toggle('fx-dr-open',!!open);}
      document.addEventListener('click',function(){setTimeout(sync,40);},true);
      sync();
    })();
    /* شريط واتساب ميبقاش فوق آخر الصفحة على الموبايل */
    if(innerWidth<=640&&!document.getElementById('fx-wa-fix')){
      var st=document.createElement('style'); st.id='fx-wa-fix';
      st.textContent='@media(max-width:640px){body{padding-bottom:104px!important}.wa{position:fixed!important;bottom:96px!important;inset-inline-end:12px!important;width:46px!important;height:46px!important;z-index:60!important}.wa svg{width:22px!important;height:22px!important}}';
      document.head.appendChild(st);
    }
  }
  function heroClean(){
    /* الخلفية: صورة واضحة + غمامة خفيفة متدرجة، ومن غير طبقتين فوق بعض */
    var g=document.querySelector('#gx-bg');
    if(g){
      var bi=getComputedStyle(g).backgroundImage;
      var m=bi.match(/url\(["']?([^"')]+)["']?\)/);
      if(m){
        g.style.setProperty('background-image','linear-gradient(180deg,rgba(4,20,14,.02) 0%,rgba(4,20,14,.08) 45%,rgba(4,20,14,.24) 100%),url("'+m[1]+'")','important');
        g.style.setProperty('background-size','cover','important');
        g.style.setProperty('background-position','center','important');
        g.style.setProperty('background-repeat','no-repeat','important');
      }
      var fb=document.querySelector('.fx-bg');
      if(fb)fb.style.setProperty('display','none','important');
    }else{
      var fb2=document.querySelector('.fx-bg');
      if(fb2)fb2.style.setProperty('background-image','linear-gradient(180deg,rgba(4,20,14,.02) 0%,rgba(4,20,14,.10) 45%,rgba(4,20,14,.26) 100%),url("images/heroes/wheat-opt.jpg")','important');
    }
    var st=document.getElementById('fx-hero-clean');
    if(!st){st=document.createElement('style');st.id='fx-hero-clean';document.head.appendChild(st);}
    st.textContent=[
      /* مفيش غمامة مسطحة على الهيرو */
      '.hero,.hero-in,.hero-copy,.kmark{box-shadow:none!important}',
      '.hero-in{background:transparent!important;background-image:none!important;backdrop-filter:none!important;-webkit-backdrop-filter:none!important;border:0!important}',
      /* بلوك النص زجاج نضيف */
      '.hero .hero-txt{background:rgba(255,255,255,.05)!important;background-image:none!important;backdrop-filter:blur(12px) saturate(1.3)!important;-webkit-backdrop-filter:blur(12px) saturate(1.3)!important;border:1px solid rgba(255,255,255,.2)!important;border-radius:22px!important;box-shadow:0 18px 44px -28px rgba(0,0,0,.65)!important;box-sizing:border-box!important}',
      /* عنوان أبيض حاد */
      '.hero h1,.hero-txt h1,.hero .lead,.hero-txt .lead,.hero-sub{color:#fff!important;-webkit-text-fill-color:#fff!important;text-shadow:0 2px 16px rgba(4,20,14,.6),0 1px 2px rgba(4,20,14,.45)!important}',
      '.hero .lead,.hero-txt .lead,.hero-sub{color:rgba(255,255,255,.9)!important;-webkit-text-fill-color:rgba(255,255,255,.9)!important;text-shadow:0 1px 10px rgba(4,20,14,.55)!important}',
      /* الصورة نفسها واضحة */
      '.hero-ph .shade{background:linear-gradient(180deg,rgba(4,20,14,0) 40%,rgba(4,20,14,.26) 100%)!important;background-image:linear-gradient(180deg,rgba(4,20,14,0) 40%,rgba(4,20,14,.26) 100%)!important}',
      /* البادج والزرارين زجاج */
      '.hero .pill{background:rgba(255,255,255,.10)!important;border:1px solid rgba(255,255,255,.28)!important;color:#fff!important;-webkit-text-fill-color:#fff!important;backdrop-filter:blur(8px)!important;-webkit-backdrop-filter:blur(8px)!important}',
      '@media(max-width:640px){.hero .hero-txt{padding:12px 11px!important;margin-bottom:10px!important}}',
      /* هيرو الصفحات الداخلية: شيل الغمامة المسطحة وسيب الصورة تبان */
      '.aghero,.ph-hero,.cd-hero,.cp-hero,.lib-hero,.hxhero,.v1-hero,.v2-hero{box-shadow:none!important}',
      '.ph-hero,.cd-hero,.cp-hero,.lib-hero{background:linear-gradient(180deg,rgba(4,20,14,.02) 0%,rgba(4,20,14,.06) 45%,rgba(4,20,14,.20) 100%)!important}',
      '.ph-hero>.wrap,.cd-hero>.wrap,.cp-hero>.wrap,.lib-hero>.wrap,.ph-hero>.ph-in{background:rgba(255,255,255,.06)!important;backdrop-filter:blur(14px) saturate(1.3)!important;-webkit-backdrop-filter:blur(14px) saturate(1.3)!important;border:1px solid rgba(255,255,255,.16)!important;border-radius:20px!important;padding:16px 14px!important;box-sizing:border-box!important}',
      '.ph-hero h1,.ph-hero p,.ph-hero .ph-lead,.ph-hero .ph-kick,.aghero-t,.aghero-p,.aghero-badge{color:#fff!important;-webkit-text-fill-color:#fff!important;text-shadow:0 2px 12px rgba(4,20,14,.55)!important}',
      '.ph-hero .bc,.ph-hero p,.ph-hero .ph-lead,.aghero-p{color:rgba(255,255,255,.88)!important;-webkit-text-fill-color:rgba(255,255,255,.88)!important}',
      '.aghero-shade{background:linear-gradient(270deg,rgba(3,22,15,.45) 0%,rgba(3,22,15,.22) 33%,rgba(3,22,15,.06) 62%,rgba(3,22,15,0) 100%),linear-gradient(0deg,rgba(3,22,15,.30) 0%,rgba(3,22,15,.03) 40%,rgba(3,22,15,.05) 100%)!important}',
      '.aghero-copy{background:rgba(255,255,255,.06)!important;backdrop-filter:blur(14px) saturate(1.3)!important;-webkit-backdrop-filter:blur(14px) saturate(1.3)!important;border:1px solid rgba(255,255,255,.16)!important;border-radius:20px!important;padding:16px 14px!important;box-sizing:border-box!important}',
      /* الزرارين في سطر واحد */
      '.hero .btns{flex-wrap:nowrap!important;gap:8px!important}',
      '.hero .b1,.hero .b2{flex:1 1 0!important;min-width:0!important;justify-content:center!important;white-space:nowrap!important;height:44px!important;padding:0 10px!important;font-size:12.5px!important}'
    ].join('\n');
  }
  function solidFix(){
    /* ١) أي طبقة ديكور مسطحة تتشال من الضغطات + شريط صورة الهيدر يبقى شفاف */
    /* ٢) أي زرار/لينك بخلفية دهبية مصمتة يتحول زجاج بحد دهبي */
    Array.prototype.forEach.call(document.querySelectorAll('a,button'),function(e){
      var c=getComputedStyle(e).backgroundColor; var m=c.match(/[\d.]+/g);
      if(!m||m.length<3)return; var a=m[3]!==undefined?parseFloat(m[3]):1; if(a<0.85)return;
      var r=+m[0],g=+m[1],b=+m[2];
      var gold=(r>170&&r<225&&g>140&&g<185&&b<100);
      if(!gold)return;
      e.style.setProperty('background','rgba(200,162,74,.18)','important');
      e.style.setProperty('background-color','rgba(200,162,74,.18)','important');
      e.style.setProperty('border','1px solid rgba(200,162,74,.65)','important');
      e.style.setProperty('box-shadow','none','important');
      var col=getComputedStyle(e).color;
      if(!/255,\s*255,\s*255/.test(col)){e.style.setProperty('color','#fff','important');e.style.setProperty('-webkit-text-fill-color','#fff','important');}
    });
    if(document.getElementById('fx-solid-fix'))return;
    var st=document.createElement('style'); st.id='fx-solid-fix';
    st.textContent=[
      '.hg-band,.hd-band{background:transparent!important;background-color:transparent!important}',
      '.aghero-shade,.aghero-bg,.hero-ph .shade,.shade,.fx-bg,#gx-bg,.hg-band,.aghero-bg img{pointer-events:none!important}',
      'select,input[type=search],input[type=text]{background:rgba(255,255,255,.08)!important;border:1px solid rgba(255,255,255,.24)!important;color:#fff!important;-webkit-text-fill-color:#fff!important}',
      'select option{background:#08281e!important;color:#fff!important}',
      '.filters,.filterbar,.fbar{background:transparent!important;background-color:transparent!important;box-shadow:none!important}',
      /* شيبس الفلاتر: زجاج غامق ونص أبيض بدل أبيض على أبيض */
      '.t-cats-row button,.t-kf,.chip,.pl{background:rgba(6,26,19,.22)!important;border:1px solid rgba(255,255,255,.28)!important;color:#fff!important;-webkit-text-fill-color:#fff!important}',
      '.t-cats-row button[aria-pressed="true"],.t-kf.on,.chip.on,.pl.on{background:rgba(200,162,74,.26)!important;border-color:rgba(200,162,74,.70)!important;color:#fff!important}',
      '.t-cats-row button i,.t-kf b{background:rgba(255,255,255,.18)!important;color:#fff!important}',
      /* بلوك «مرض النهارده» وهو مقفول: جسمه كان لسه بيتحسب فوق صف الفلاتر وياكل ضغطات اللينكات */
      'details.hd-dayblk:not([open])>.bd,details:not([open])>.bd{display:none!important}',
      /* نص غامق فوق صورة = تباين وحش: يبقى أبيض */
      '.agback,.agback *,.bc,.bc *,.hd-back,.crumbs,.crumbs *{color:#fff!important;-webkit-text-fill-color:#fff!important;text-shadow:0 1px 8px rgba(0,0,0,.55)!important}',
      /* زرار دهبي متدرج = زجاج بحد دهبي، والنص أبيض */
      '.aghero-btn.go,.aghero-btn,.go.aghero-btn{background:rgba(200,162,74,.10)!important;background-image:none!important;border:1px solid rgba(200,162,74,.55)!important;color:#fff!important;-webkit-text-fill-color:#fff!important;box-shadow:none!important;backdrop-filter:blur(8px)!important;-webkit-backdrop-filter:blur(8px)!important}',
      /* لينكات فوق صورة بنص أخضر غامق = تباين وحش */
      'a.fx-named,span.fx-named,em.fx-named,.fx-named a,a.fx-named *,a.fx-named b,a.fx-named strong,.fx-named a *{color:#fff!important;-webkit-text-fill-color:#fff!important;text-shadow:0 1px 6px rgba(0,0,0,.5)!important}',
      /* شريط البرومو فوق الصور: نص أبيض على صورة فاتحة — خلفية أغمق شوية عشان يفضل مقروء */
      'a.fx-named{background:rgba(6,26,19,.34)!important}',
      /* نتايج البحث تحت شريط البحث على طول، مش فوقه */
      '.ats-wrap{flex-wrap:wrap!important;align-items:flex-start!important}',
      '.ats-card,.ats-lbl,.ats-f{order:1!important}',
      '.ats-box{order:2!important;flex:0 0 100%!important;width:100%!important;max-width:100%!important;margin:6px 0 0!important;max-height:52vh!important;overflow:auto!important;position:relative!important;z-index:1200!important}'
    ].join('\n');
    document.head.appendChild(st);
  }
  function menuGuard(){
    /* شبكة أمان لزرار المنيو: بيشتغل حتى لو سكربت الصفحة نفسه ماسكش الكليك */
    if(document.getElementById('fx-menu-guard'))return;
    var s=document.createElement('style'); s.id='fx-menu-guard';
    s.textContent='.hg-menu,.hg-burger{position:relative!important;z-index:95!important;pointer-events:auto!important;touch-action:manipulation!important;cursor:pointer!important}.hg-menu svg,.hg-burger svg{pointer-events:none!important}';
    document.head.appendChild(s);
    var last=0, swallow=false;
    function hit(t){return t&&t.closest&&t.closest('.hg-menu,.hg-burger');}
    function toggle(e){
      var b=hit(e.target); if(!b)return;
      var d=document.querySelector('#hg-drawer,.hg-dr'); if(!d)return;
      var now=Date.now(); if(now-last<350)return; last=now;
      var open=!d.classList.contains('open');
      d.classList.toggle('open',open);
      b.setAttribute('aria-expanded',open?'true':'false');
      document.body.classList.toggle('fx-dr-open',open);
      document.documentElement.style.overflow=open?'hidden':'';
      swallow=true; setTimeout(function(){swallow=false;},450);
    }
    document.addEventListener('pointerdown',toggle,true);
    document.addEventListener('click',function(e){
      if(!swallow)return; if(!hit(e.target))return;
      e.stopPropagation(); e.preventDefault();
    },true);
  }
  function stickyNav(){
    if(pillHdr())return;
    /* هيدر ثابت على الموبايل + شريط أزرار ظاهر لكل قسم (مش درج مخفي) */
    if(document.getElementById('fx-sticky-nav'))return;
    var st=document.createElement('style'); st.id='fx-sticky-nav';
    st.textContent=[
      '@media(max-width:1120px){',
        'header.hg,.hd,.hdr{position:fixed!important;top:0!important;left:0!important;right:0!important;z-index:900!important;margin:0!important}',
        'body{padding-top:calc(var(--fxh,56px) + var(--fxb,78px) + 10px)!important}',
        '.ats-wrap.fixed{top:calc(var(--fxh,56px) + var(--fxb,78px) + 6px)!important}',
        '.hg-band,.hd-band{height:var(--fxh,56px)!important}',
      '}',
      'html body>#fx-secbar{position:fixed!important;left:0!important;right:0!important;top:56px!important;z-index:899!important;display:flex!important;direction:rtl!important;flex-wrap:wrap!important;justify-content:flex-start!important;gap:5px;align-items:center;padding:6px 10px;overflow:visible;white-space:normal;background:rgba(4,20,14,.55)!important;backdrop-filter:blur(14px) saturate(1.2);-webkit-backdrop-filter:blur(14px) saturate(1.2);border-bottom:1px solid rgba(255,255,255,.14);scrollbar-width:none}',
      'html body>#fx-secbar::-webkit-scrollbar{display:none}',
      'html body>#fx-secbar a{flex:0 0 auto;display:inline-flex!important;align-items:center;height:30px;padding:0 9px;border-radius:999px;background:rgba(255,255,255,.10)!important;border:1px solid rgba(255,255,255,.30)!important;color:#fff!important;-webkit-text-fill-color:#fff!important;font-size:11.5px;font-weight:800;text-decoration:none;text-shadow:0 1px 3px rgba(0,0,0,.45)}',
      'html body>#fx-secbar a.on{background:rgba(200,162,74,.22)!important;border-color:rgba(200,162,74,.65)!important}',
      '@media(min-width:1121px){html body>#fx-secbar{display:none!important}body{padding-top:0!important}}'
    ].join('');
    document.head.appendChild(st);
    if(innerWidth>1120)return;
    var bar=document.createElement('div'); bar.id='fx-secbar';
    var here=(location.pathname.split('/').pop()||'index.html').toLowerCase();
    var items=[['index.html','الرئيسية'],['crops.html','المحاصيل'],['amrad.html','الأمراض'],['actives.html','المستحضرات'],['library.html','المكتبة'],['videos.html','الفيديوهات'],['faq.html','أسئلة']];
    items.forEach(function(it){
      var a=document.createElement('a'); a.href=it[0]; a.textContent=it[1];
      if(here===it[0]||(here===''&&it[0]==='index.html'))a.className='on';
      bar.appendChild(a);
    });
    document.body.appendChild(bar);
    var act=bar.querySelector('a.on');
    if(act){try{bar.scrollLeft=-Math.max(0,act.offsetLeft-70);}catch(e){}}
    var hdr=document.querySelector('header.hg,.hd,.hdr');
    if(hdr){
      var pad=function(){
        var hh=hdr.offsetHeight||56, bh=bar.offsetHeight||48;
        var de=document.documentElement;
        de.style.setProperty('--fxh',hh+'px');
        de.style.setProperty('--fxb',bh+'px');
        /* الشريط بيبدأ من آخر الهيدر بالظبط — قبل كده صورة الهيدر (104px) كانت بتغطي نص البيلز */
        bar.style.setProperty('top',hh+'px','important');
        document.body.style.setProperty('padding-top',(hh+bh+10)+'px','important');
      };
      pad(); setTimeout(pad,600); setTimeout(pad,1600);
    }
  }
  function cropCats(){
    /* زرار «الكل» في «أقسام المحصول» كان بيطلع دايرة بيضا فاضية — بنشيله وبنخلي الضغط على القسم يلغي الفلتر */
    var row=document.querySelector('.t-cats-row');
    if(!row||row.dataset.fxCats)return;
    row.dataset.fxCats='1';
    var all=row.querySelector('button[data-k="all"]');
    if(all){all.style.setProperty('display','none','important');all.style.setProperty('visibility','hidden','important');}
    row.addEventListener('click',function(e){
      var b=e.target.closest&&e.target.closest('button');
      if(!b||b===all)return;
      if(b.getAttribute('aria-pressed')==='true'&&all)setTimeout(function(){try{all.click();}catch(x){}},0);
    },true);
  }
  function clickFix(){
    /* ١) شريط الحرارة في الهيدر كان بيروح على weather.html — الصفحة دي مش موجودة، فبيقع على صفحة الأمراض. بنشيل اللينك ونسيب الرقم */
    function fixWx(){
      Array.prototype.forEach.call(document.querySelectorAll('a[href$="weather.html"]'),function(a){
        a.setAttribute('href','spray-weather.html');
        a.setAttribute('title','الطقس والرش');
        a.removeAttribute('aria-disabled');
        a.removeAttribute('role');
        a.style.setProperty('cursor','pointer','important');
      });
    }
    fixWx(); setTimeout(fixWx,400); setTimeout(fixWx,1200); setTimeout(fixWx,2600);
    /* ٢) زرار تكبير الصورة .am-z كان ميت — بنفتح الصورة الكبيرة في طبقة */
    if(!document.getElementById('fx-zoom')){
      var ov=document.createElement('div'); ov.id='fx-zoom';
      ov.style.cssText='position:fixed;inset:0;z-index:9999;display:none;align-items:center;justify-content:center;background:rgba(2,10,7,.92);-webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px);padding:14px;cursor:zoom-out';
      var im=document.createElement('img'); im.alt='';
      im.style.cssText='max-width:100%;max-height:100%;border-radius:14px;box-shadow:0 20px 60px rgba(0,0,0,.6)';
      ov.appendChild(im); document.body.appendChild(ov);
      ov.addEventListener('click',function(){ov.style.display='none';im.removeAttribute('src');});
      var openZoom=function(b){var src=b.getAttribute('data-full');if(!src)return;im.src=src;ov.style.display='flex';};
      Array.prototype.forEach.call(document.querySelectorAll('.am-z,[data-full]'),function(b){
        if(b.dataset.fxZoom)return; b.dataset.fxZoom='1';
        b.addEventListener('click',function(e){e.preventDefault();e.stopPropagation();openZoom(b);},true);
      });
    }
    /* ٣) لينكات فاضية href="#" من غير أي محتوى */
    Array.prototype.forEach.call(document.querySelectorAll('a[href="#"]'),function(a){
      if(!(a.textContent||'').trim()&&!a.querySelector('svg,img'))a.style.setProperty('display','none','important');
    });
  }
  function homeSlim(){
    /* الرئيسية: الهيدر + الهيرو + البحث بس. أقسام الموقع والبيلز بتتنقل جوه درج المنيو */
    var isHome=(location.pathname==='/'||/index\.html$/.test(location.pathname));
    if(!isHome)return;
    var dr=document.querySelector('#hg-drawer .hg-dr-in');
    if(!dr)return;
    var have={};
    Array.prototype.forEach.call(dr.querySelectorAll('a'),function(x){have[(x.getAttribute('href')||'').trim()]=1;});
    function mkGroup(title,anchors,label){
      var grp=document.createElement('div'); grp.className='hg-grp';
      var t=document.createElement('span'); t.className='hg-grp-t'; t.textContent=title; grp.appendChild(t);
      Array.prototype.forEach.call(anchors,function(a){
        var hr=(a.getAttribute('href')||'').trim();
        if(!hr||have[hr])return; have[hr]=1;
        var lb=label?label(a):((a.querySelector('h3,h2,b,strong')||a).textContent||'');
        lb=lb.replace(/\s+/g,' ').trim();
        if(!lb)return;
        var c=document.createElement('a'); c.href=hr; c.textContent=lb;
        grp.appendChild(c);
      });
      return grp.children.length>1?grp:null;
    }
    var svc=document.querySelector('section.svc');
    if(svc && !svc.dataset.fxSlim){
      svc.dataset.fxSlim='1';
      var g=mkGroup('أقسام الموقع', svc.querySelectorAll('a.card,a.allb'));
      if(g) dr.insertBefore(g, dr.firstChild);
      svc.style.setProperty('display','none','important');
    }
    /* البيلز اللي تحت شريط البحث في الرئيسية (دليل المحاصيل/الأمراض/النسخة الاحترافية...) بتتنقل جوه المنيو */
    var pc=document.querySelector('.hg-dirs')||document.querySelector('.pro-chips');
    if(pc && !pc.dataset.fxSlim){
      pc.dataset.fxSlim='1';
      var g2=mkGroup('روابط سريعة', pc.querySelectorAll('a'));
      if(g2){
        var firstGrp=dr.querySelector('.hg-grp');
        if(firstGrp&&firstGrp.nextSibling) dr.insertBefore(g2, firstGrp.nextSibling);
        else dr.insertBefore(g2, dr.firstChild);
      }
      pc.style.setProperty('display','none','important');
    }
  }
  function drawerGlass(){
    /* عناصر المنيو تبقى زجاج شفاف زي باقي الموقع، مش مربعات غامقة مصمتة */
    if(document.getElementById('fx-drawer-glass'))return;
    var st=document.createElement('style'); st.id='fx-drawer-glass';
    st.textContent=[
      '#hg-drawer,#hg-drawer.open{background:rgba(4,20,14,.30)!important;backdrop-filter:blur(64px) saturate(1.4)!important;-webkit-backdrop-filter:blur(64px) saturate(1.4)!important}',
      '#hg-drawer .hg-dr-in a{background:rgba(255,255,255,.10)!important;border:1px solid rgba(255,255,255,.30)!important;',
      'backdrop-filter:blur(16px) saturate(1.25)!important;-webkit-backdrop-filter:blur(16px) saturate(1.25)!important;box-shadow:none!important}',
      '#hg-drawer .hg-dr-in a.on{background:rgba(200,162,74,.22)!important;border-color:rgba(200,162,74,.62)!important}',
      '#hg-drawer .hg-dr-in .hg-grp a{background:rgba(255,255,255,.08)!important}',
      '#hg-drawer .hg-dr-in a.hg-dr-cta{background:rgba(37,180,110,.22)!important;border-color:rgba(37,180,110,.55)!important}'
    ].join('');
    document.head.appendChild(st);
  }
  function stuckBar(){
    /* زجاج على أقصى شفافية: الخلفية شبه شفافة تمامًا والوضوح من البلور مش من العتامة */
    if(!document.getElementById('fx-glass-max')){
      var st=document.createElement('style'); st.id='fx-glass-max';
      st.textContent=[
        'html body header.hg:not(#fxmax),html body header.hd:not(#fxmax),html body header.hd-v3:not(#fxmax){background:rgba(6,26,14,.16)!important;backdrop-filter:blur(120px) saturate(1.45)!important;-webkit-backdrop-filter:blur(120px) saturate(1.45)!important;border:0!important;box-shadow:none!important}',
        'html body .shell-top:not(#fxmax){background:rgba(6,26,14,.16)!important;backdrop-filter:blur(120px) saturate(1.45)!important;-webkit-backdrop-filter:blur(120px) saturate(1.45)!important;border:0!important;box-shadow:none!important}',
        'html body .shell-top:not(#fxmax) .bar{background:rgba(6,26,14,.14)!important;border:0!important}',
        'html body .hg-band:not(#fxmax),html body .hd-band:not(#fxmax){background:transparent!important;-webkit-mask-image:none!important;mask-image:none!important}',
        'html body .hg-band:not(#fxmax) img,html body .hd-band:not(#fxmax) img{opacity:0!important}',
        'html body .hg-band:not(#fxmax):after,html body .hd-band:not(#fxmax):after{background:transparent!important}',
        'html body>#fx-secbar a{text-shadow:0 1px 6px rgba(0,0,0,.55)!important}','html body>#fx-secbar{background:rgba(6,26,14,.16)!important;backdrop-filter:blur(120px) saturate(1.45)!important;-webkit-backdrop-filter:blur(120px) saturate(1.45)!important;border-bottom:1px solid rgba(255,255,255,.16)!important}',
        'html body .ats-wrap.fixed:not(#fxmax) .ats-card{background:rgba(255,255,255,.26)!important;backdrop-filter:blur(30px) saturate(1.8) contrast(1.04)!important;-webkit-backdrop-filter:blur(30px) saturate(1.8) contrast(1.04)!important;border-color:rgba(255,255,255,.58)!important}',
        'html body .ats-wrap.fixed:not(#fxmax){background:linear-gradient(180deg,rgba(6,26,14,.96),rgba(6,26,14,.92))!important;backdrop-filter:blur(18px) saturate(1.2)!important;-webkit-backdrop-filter:blur(18px) saturate(1.2)!important;border:0!important;border-bottom:1px solid rgba(255,255,255,.16)!important;box-shadow:0 12px 26px -20px rgba(0,0,0,.8)!important}'
      ].join('');
      document.head.appendChild(st);
    }
    if(window.__fxStuckWired)return; window.__fxStuckWired=1;
    var upd=function(){document.body.classList.toggle('fx-stuck',(window.scrollY||document.documentElement.scrollTop||0)>40)};
    upd(); window.addEventListener('scroll',upd,{passive:true});
  }
  function brightSolid(){
    /* مسح شامل: أي بلوك/زر/شيب/بادج لسه بخلفية مصمتة يتحول زجاج شفاف بنفس لونه */
    var all=document.querySelectorAll('body *');
    for(var i=0;i<all.length;i++){
      var e=all[i], t=e.tagName;
      if(e.dataset&&e.dataset.fxGlass==='1')continue;
      if(t==='IMG'||t==='SVG'||t==='VIDEO'||t==='CANVAS'||t==='INPUT'||t==='SELECT'||t==='TEXTAREA'||t==='BR'||t==='HR'||t==='OPTION')continue;
      if(e.closest&&(e.closest('.shell-top')||e.closest('#hg-drawer')||e.closest('#fx-secbar')||e.closest('.ats-wrap')||e.closest('.ct-rows')||e.closest('.fx-skip')||e.closest('.noimg')||(pillHdr()&&e.closest('header.hg'))))continue;
      var sig=((e.id||'')+' '+(e.className||'').toString());
      if(/(fx-ps|gx-bg|ag-bg|hg-band|hd-band|aghero|hero-bg|hero-shade|\bscrim\b|\bshade\b|\bveil\b)/.test(sig))continue;
      var c=getComputedStyle(e); if(c.display==='none'||c.visibility==='hidden'||c.opacity==='0')continue;
      var r=e.getBoundingClientRect(); if(r.width<36||r.height<18)continue;
      if(c.position==='fixed'&&r.width>=innerWidth*0.85&&r.height>=innerHeight*0.5)continue;   /* طبقات الخلفية الثابتة */
      var bg=(c.backgroundColor||''), m=bg.match(/rgba?\(([^)]+)\)/);
      var q=m?m[1].split(',').map(Number):[0,0,0,0]; var al=q.length>3?q[3]:1;
      var hasGrad=(c.backgroundImage&&c.backgroundImage.indexOf('gradient')>-1);
      var solid=(al>=0.55 && !(q[0]===0&&q[1]===0&&q[2]===0)) || hasGrad;
      if(!solid)continue;
      var orange=(q[0]>=200&&q[1]>=60&&q[1]<=150&&q[2]<=70);
      if(orange && !hasGrad)continue;
      var col = hasGrad ? 'rgba(6,26,14,.42)' : 'rgba('+q[0]+','+q[1]+','+q[2]+',.18)';
      e.style.setProperty('background',col,'important');
      e.style.setProperty('background-image','none','important');
      e.style.setProperty('border','1px solid rgba(255,255,255,.26)','important');
      e.style.setProperty('backdrop-filter','blur(14px) saturate(1.25)','important');
      e.style.setProperty('-webkit-backdrop-filter','blur(14px) saturate(1.25)','important');
      if(e.dataset)e.dataset.fxGlass='1';
      var light=(!hasGrad && (q[0]+q[1]+q[2])/3>150);
      var group=[e].concat([].slice.call(e.querySelectorAll('*')));
      group.forEach(function(k){
        var km=(getComputedStyle(k).color||'').match(/rgba?\(([^)]+)\)/); if(!km)return;
        var z=km[1].split(',').map(Number); var lum=(z[0]+z[1]+z[2])/3;
        if(light ? lum<200 : lum<170){ k.style.setProperty('color','#fff','important'); k.style.setProperty('-webkit-text-fill-color','#fff','important'); }
      });
    }
  }

  /* == آخر باس: كروت الموقع كلها زجاج غامق ٣٠٪ + blur 26 + نص أبيض (مع استثناءات البرتقالي والذهبي) == */
  function finalGlass(){
    var SEL='.fx-named,.fx-g30,.gal-card,.card,.lnk,.pg-card,.step,.stp-step,.calc-card,.sl-row,.t-fold,.sec,.box,.thumb,.faq-item,.plan-row,.cal-prod,.am-tr,.nv-b';
    var SKIP='header,.hd,.hg,#hg-drawer,.hg-band,.aghero-shade,.fx-ps,.fr-badge,.frac,.chip,.g-chip,.gold,.gold-chip,.btn-o,.btn-orange,.actives-badge,.k-badge';
    function warm(el){ /* برتقالي/ذهبي مصمت: نسيبه زي ما هو */
      var m=getComputedStyle(el).backgroundColor.match(/[\d.]+/g); if(!m||m.length<3) return false;
      var a=m[3]!==undefined?parseFloat(m[3]):1, r=+m[0], g=+m[1], b=+m[2];
      return a>0.5 && r>170 && g>60 && g<205 && b<120;
    }
    Array.prototype.forEach.call(document.querySelectorAll(SEL),function(el){
      if(el.closest(SKIP)||warm(el))return;
      /* عناصر نصية جوه صفوف الكروت: متاخدش خلفية زجاج — كانت بتطلع «بار» فاضي مكان الرقم */
      if(/^(B|I|EM|STRONG|SMALL|U|MARK)$/.test(el.tagName)||el.closest('.ct-sum,.ct-t,.gal-card .t'))return;
      var cs=getComputedStyle(el);
      if(cs.display==='none'||cs.visibility==='hidden')return;
      var q=el.getBoundingClientRect(); if(q.width<60||q.height<18)return;
      el.classList.add('fx-g30');
      el.style.setProperty('background-color','rgba(6,26,19,.30)','important');
      el.style.setProperty('background-image','none','important');
      el.style.setProperty('-webkit-backdrop-filter','blur(26px) saturate(1.3)','important');
      el.style.setProperty('backdrop-filter','blur(26px) saturate(1.3)','important');
      if(parseFloat(cs.borderTopWidth)>=1) el.style.setProperty('border-color','rgba(255,255,255,.26)','important');
      el.style.setProperty('box-shadow','0 18px 44px -30px rgba(0,0,0,.8)','important');
      el.style.setProperty('color','#fff','important');
      el.style.setProperty('-webkit-text-fill-color','#fff','important');
      el.style.setProperty('text-shadow','0 1px 4px rgba(0,0,0,.7)','important');
      Array.prototype.forEach.call(el.querySelectorAll('h1,h2,h3,h4,h5,b,strong,em,label,.t,.t b,.ct-t b'),function(k){
        if(k.closest(SKIP)||warm(k))return;
        k.style.setProperty('color','#fff','important');
        k.style.setProperty('-webkit-text-fill-color','#fff','important');
        k.style.setProperty('text-shadow','0 1px 4px rgba(0,0,0,.7)','important');
      });
      Array.prototype.forEach.call(el.querySelectorAll('p,li,span,i,small,div'),function(k){
        if(k.closest(SKIP)||warm(k))return;
        var t=false; for(var i=0;i<k.childNodes.length;i++){if(k.childNodes[i].nodeType===3&&k.childNodes[i].textContent.trim()){t=true;break}}
        if(!t)return;
        k.style.setProperty('color','rgba(255,255,255,.9)','important');
        k.style.setProperty('-webkit-text-fill-color','rgba(255,255,255,.9)','important');
        k.style.setProperty('text-shadow','0 1px 4px rgba(0,0,0,.65)','important');
      });
    });
  }


  /* مربع الطقس في الهيدر: نفس مقاس وشكل زرار المنيو والكاميرا بالظبط */
  function hdrTemp(){
    if(pillHdr())return;
    var tp=document.querySelector('header.hg .hg-temp,.hg-bar>.hg-temp'); if(!tp)return;
    var st={'width':'36px','min-width':'36px','height':'36px','border-radius':'11px','padding':'0','flex':'0 0 36px',
      'font-size':'12.5px','font-weight':'900','line-height':'1','background-color':'rgba(255,255,255,.13)',
      'border':'1px solid rgba(255,255,255,.3)','color':'#fff','-webkit-text-fill-color':'#fff',
      'text-shadow':'0 1px 4px rgba(0,0,0,.6)','display':'inline-flex','align-items':'center','justify-content':'center',
      'backdrop-filter':'none','-webkit-backdrop-filter':'none'};
    for(var k in st) tp.style.setProperty(k,st[k],'important');
  }

  function all(){inject();photoSections();named();big();sweep();photo();hardFix();glassAll();proLinks();pageBackdrop();glassify();footerFix();headGlass();stripBands();headerFix();heroClean();solidFix();menuGuard();stickyNav();cropCats();clickFix();homeSlim();drawerGlass();surfaceText();stuckBar();brightSolid();finalGlass();hdrTemp()}
  all();
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',all);
  setTimeout(all,500); setTimeout(all,1500); setTimeout(all,3000);
})();

/* header nav row removed: links live in the hamburger drawer only */
(function(){function kill(){var s=document.getElementById('fx-secbar');if(s){s.style.setProperty('display','none','important');s.remove();}var d=document.querySelector('.hg-drawer');if(d){d.style.setProperty('background','rgba(6,26,19,.94)','important');}}kill();document.addEventListener('DOMContentLoaded',kill);setTimeout(kill,300);setTimeout(kill,1200);setTimeout(kill,2500);})();

;
/* js/hg-swap.js */
/* الهيدر الزجاجي:
   - الشرائط التلاتة (دليل المحاصيل / الأمراض والآفات / النسخة الاحترافية) جوه الهيدر
     في مكان درجة الحرارة، في سطر واحد وحجم صغير.
   - درجة الحرارة تنزل تحت الهيدر في مكان الشرائط، جوه سطر البحث الرفيع.
   - زرار الرجوع يبقى جنب زرار البحث بالظبط.
*/
(function(){
  if(window.__hgSwap2) return; window.__hgSwap2=1;

  var CHIPS='<a href="crops-pro.html">دليل المحاصيل</a>'
           +'<a href="amrad-pro.html">الأمراض والآفات</a>'
           +'<a class="gold" href="library-pro.html">النسخة الاحترافية</a>';


  var CSS=''
  +'.ats-wrap{padding:4px clamp(8px,calc((100vw - 1210px)/2 + 6px),300px) 5px!important;margin:0!important;display:flex!important;align-items:center!important;justify-content:flex-start!important;gap:8px!important;background:transparent!important;border:0!important;box-shadow:none!important}'
  +'.ats-card{display:flex!important;align-items:center!important;gap:6px!important;min-height:32px!important;height:34px!important;max-width:none!important;flex:1 1 auto!important;margin:0!important;padding:0 8px!important;border-radius:10px!important;background:rgba(6,26,19,.55)!important;border:1px solid rgba(255,255,255,.26)!important;-webkit-backdrop-filter:blur(20px) saturate(1.2)!important;backdrop-filter:blur(20px) saturate(1.2)!important;box-shadow:none!important}'
  +'.ats-lbl{display:none!important}'
  +'.ats-f{flex:1 1 auto!important;min-width:0!important;display:flex!important;align-items:center!important;gap:5px!important;background:transparent!important;background-color:transparent!important;border:0!important;padding:0!important;box-shadow:none!important;border-radius:0!important;-webkit-backdrop-filter:none!important;backdrop-filter:none!important}'
  +'.ats-card .ats-f input,.ats-card #ats-q{background:transparent!important;background-color:transparent!important;border:0!important;box-shadow:none!important;height:auto!important}'
  +'.ats-f input{padding:5px 3px!important;font-size:13.5px!important;line-height:1.2!important;color:#fff!important;text-shadow:0 1px 3px rgba(0,0,0,.55)!important;background:transparent!important;border:0!important}'
  +'.ats-f input::placeholder{color:rgba(255,255,255,.94)!important;text-shadow:0 1px 3px rgba(0,0,0,.55)!important}'
  +'.ats-ic{color:#F3DCA4!important;font-size:14px!important}'
  +'.ats-go{padding:6px 13px!important;font-size:12px!important;border-radius:8px!important;text-shadow:none!important}'
  +'.ats-card .hg-temp{display:inline-flex!important;align-items:center!important;justify-content:center!important;min-width:46px!important;height:28px!important;padding:0 8px!important;border-radius:9px!important;font-family:inherit!important;font-size:11.5px!important;font-weight:900!important;line-height:1!important;text-decoration:none!important;color:#fff!important;text-shadow:none!important;flex:0 0 auto!important;background:rgba(6,26,19,.55)!important;border:1px solid rgba(255,255,255,.26)!important;overflow:visible!important;margin-inline-end:2px!important}'
  +'@media(max-width:560px){.ats-wrap{padding:2px 8px 4px!important;gap:6px!important}.ats-card{height:31px!important;min-height:31px!important;border-radius:9px!important}.ats-f input{font-size:13px!important}.ats-go{padding:5px 10px!important;font-size:11.5px!important}.ats-card .hg-temp{min-width:40px!important;height:26px!important;font-size:11px!important;padding:0 6px!important}}';
  function ensureCSS(){ var old=document.getElementById('gx-ats-css');
    if(old){ document.head.appendChild(old); return; }
    var st=document.createElement('style'); st.id='gx-ats-css'; st.textContent=CSS; document.head.appendChild(st); }


  /* الشرائط تتزق على الشمال وتتحاذى مع حد شريط البحث */
  function alignDirs(dirs){
    var card=document.querySelector('.ats-card');
    if(!card){ return; }
    if(window.innerWidth>=700){
      var cr=card.getBoundingClientRect(), dr=dirs.getBoundingClientRect();
      var off=Math.max(0,Math.round(cr.left-dr.left));
      dirs.style.paddingLeft=off+'px'; dirs.style.paddingRight='0';
    } else {
      dirs.style.paddingLeft=''; dirs.style.paddingRight='';
    }
  }
  var rt=null;
  window.addEventListener('resize',function(){ clearTimeout(rt); rt=setTimeout(function(){ var d=document.querySelector('.hg-dirs'); if(d) alignDirs(d); },150); });
  function go(){
    ensureCSS();
    var hg=document.querySelector('header.hg');
    if(!hg) return;
    var bar=hg.querySelector('.hg-bar')||hg;
    var tools=bar.querySelector('.hg-tools');

    /* 1) الشرائط جوه الهيدر */
    var dirs=document.querySelector('.hg-dirs')||bar.querySelector('.hg-dirs');
    if(!dirs){
      dirs=document.createElement('div');
      dirs.className='hg-dirs';
      dirs.setAttribute('aria-label','الأقسام الرئيسية');
      dirs.innerHTML=CHIPS;
    }
    /* الشرائط تحت شريط البحث بالظبط، مش جوه الهيدر */
    var anchor=document.querySelector('.ats-wrap')||document.querySelector('.hg-sub')||hg;
    if(dirs.previousElementSibling!==anchor){
      anchor.parentNode.insertBefore(dirs,anchor.nextSibling);
    }
    alignDirs(dirs);
    var pc=document.querySelector('.pro-chips');
    if(pc&&pc.parentNode) pc.parentNode.removeChild(pc);

    /* 2) درجة الحرارة جوه صف الهيدر نفسه — قاعدة ثابتة */
    var temp=document.querySelector('header.hg .hg-temp')||document.querySelector('.hg-temp');
    if(temp){
      var logo=bar.querySelector('.hg-logo');
      if(logo&&logo.parentNode===bar){
        if(temp.parentNode!==bar||temp.previousElementSibling!==logo) bar.insertBefore(temp,logo.nextSibling);
      }else{
        var tls=bar.querySelector('.hg-tools');
        if(tls&&tls.parentNode===bar){ bar.insertBefore(temp,tls.nextSibling); }
        else if(temp.parentNode!==bar){ bar.appendChild(temp); }
      }
    }

    /* 3) الرجوع جنب البحث */
    var search=tools?tools.querySelector('.hg-ic[href*="search"]'):null;
    var back=document.querySelector('.hg-mini.hg-back');
    if(back&&search&&back.parentNode===tools&&back.nextElementSibling!==search){
      tools.insertBefore(back,search);
    }

    document.documentElement.style.setProperty('--ats-top',Math.round(hg.getBoundingClientRect().bottom)+'px');
  }

  function boot(){ go(); setTimeout(go,200); setTimeout(go,700); setTimeout(go,1500); }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',boot);
  else boot();
  window.addEventListener('load',boot);
})();

;
/* js/agro-topsearch.js */
/* شريط بحث موحّد: زجاج شفاف + ثابت تحت الهيدر، في كل صفحات الموقع
   - لو الصفحة عندها شريط بحث في الهيرو (زي صفحة المحاصيل) بنثبّت هو نفسه
   - لو مفيش، بنعمل شريط بحث موحّد بعد الهيدر */
(function(){
  if(window.__agroTopSearch) return; window.__agroTopSearch=1;

  function ready(fn){ if(document.readyState!=='loading') fn(); else document.addEventListener('DOMContentLoaded',fn); }

  var CSS=''
   +'.ats-wrap{position:relative;z-index:880;padding:6px 12px 8px;margin:0 0 2px;transition:background .2s,box-shadow .2s}'
   +'.ats-wrap.fixed{position:fixed!important;inset-inline:0!important;top:var(--ats-top,0px)!important;margin:0!important;z-index:880!important;background:rgba(6,22,16,.90)!important;-webkit-backdrop-filter:blur(14px) saturate(1.1)!important;backdrop-filter:blur(14px) saturate(1.1)!important;border-bottom:1px solid rgba(255,255,255,.14)!important;box-shadow:0 10px 24px -20px rgba(0,0,0,.7)}'
   +'.ats-ph{display:none}'
   +'.ats-card{position:relative;display:block!important;max-width:760px;margin:0 auto;border-radius:14px;background:rgba(255,255,255,.12)!important;-webkit-backdrop-filter:blur(10px) saturate(1.15);backdrop-filter:blur(10px) saturate(1.15);border:1px solid rgba(255,255,255,.42)!important;box-shadow:0 6px 18px -14px rgba(0,0,0,.7)!important;padding:6px 9px 6px}'
   +'.ats-wrap{background:rgba(6,22,16,.62)!important;-webkit-backdrop-filter:blur(14px) saturate(1.15)!important;backdrop-filter:blur(14px) saturate(1.15)!important;border-bottom:1px solid rgba(255,255,255,.18)!important;box-shadow:0 10px 22px -18px rgba(0,0,0,.8)!important}'
   +'.ats-f{background:rgba(255,255,255,.18)!important;border:1px solid rgba(255,255,255,.45)!important}'
   +'.ats-wrap .ats-card .ats-go,.ats-wrap .ats-go{background:#E8912A!important;background-image:none!important;border:1px solid rgba(255,255,255,.35)!important;border-radius:9px!important;box-shadow:0 4px 12px -6px rgba(0,0,0,.5)!important;color:#20160a!important;-webkit-text-fill-color:#20160a!important;font-weight:900!important}'
   +'.ats-wrap.fixed .ats-card{background:rgba(255,255,255,.06)!important;border-color:rgba(255,255,255,.22)!important}'
   +'.ats-lbl{display:block!important;margin:0 2px 4px!important;padding:0!important;background:none!important;border:0!important;font-size:11px!important;font-weight:800!important;line-height:1.4!important;color:rgba(255,255,255,.85)!important}'
   +'.ats-f{display:flex;align-items:center;gap:5px;background:rgba(255,255,255,.12);border:1px solid rgba(255,255,255,.28);border-radius:12px;padding:2px 8px 2px 4px}'
   +'.ats-ic{flex:0 0 auto;color:#e3c469;font-size:15px;line-height:1;display:inline-flex}'
   +'.ats-f input{flex:1;min-width:0;border:0;outline:0;background:transparent !important;box-shadow:none !important;font-family:inherit;font-size:14.5px;padding:8px 4px;color:#fff}'
   +'.ats-f input::placeholder{color:rgba(255,255,255,.75);opacity:1}'
   +'.ats-f input::-webkit-search-cancel-button{display:none}'
   +'.ats-x{flex:0 0 auto;width:22px;height:22px;border-radius:50%;border:1px solid rgba(255,255,255,.35);background:rgba(255,255,255,.16);color:#fff;font-size:13px;line-height:1;cursor:pointer;display:none;align-items:center;justify-content:center;font-family:inherit}'
   +'.ats-x.on{display:inline-flex}'
   +'.ats-go{flex:0 0 auto;background:#c9a227;color:#1b1405;font-weight:900;font-size:12.5px;padding:8px 13px;border-radius:9px;text-decoration:none;display:inline-flex;align-items:center}'
   +'.ats-box{max-width:760px;margin:6px auto 0;background:rgba(20,60,44,.94);-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px);border:1px solid rgba(255,255,255,.22);border-radius:12px;padding:6px 4px;max-height:60vh;overflow:auto}'
   +'.ats-box[hidden]{display:none}'
   +'.ats-box a,.ats-box b,.ats-box strong,.ats-box *{color:#fff}'
   +'.ats-wrap:focus-within .ats-card{border-color:rgba(122,232,175,.9);box-shadow:0 0 0 2px rgba(70,200,140,.2)}'
   +'.ats-wrap{display:flex!important;align-items:center!important;gap:8px!important}'
   +'.ats-card{flex:1 1 auto!important;min-width:0!important}'
   +'.ats-back{position:absolute!important;right:6px!important;left:auto!important;top:50%!important;transform:translateY(-50%)!important;order:0!important;width:36px!important;height:36px!important;min-width:36px!important;display:inline-flex!important;align-items:center!important;justify-content:center!important;border-radius:12px!important;background:rgba(255,255,255,.16)!important;border:1px solid rgba(255,255,255,.42)!important;color:#fff!important;text-decoration:none!important;box-shadow:0 6px 16px -12px rgba(0,0,0,.7)!important;margin:0!important;padding:0!important}'
   +'.ats-wrap{position:relative!important}'
   +'.ats-wrap:has(.hg-back) .ats-card{margin-right:46px!important;margin-left:auto!important}'
   +'.ats-back svg{width:16px!important;height:16px!important;stroke:#fff!important;fill:none!important}'
   +'@media(max-width:560px){.ats-wrap{padding:3px 8px 5px}.ats-lbl{display:none!important}.ats-card{padding:3px 6px;border-radius:12px}.ats-f{padding:1px 6px 1px 2px;border-radius:10px}.ats-f input{font-size:14px;padding:7px 3px}.ats-go{font-size:12px;padding:6px 11px;border-radius:8px}.ats-ic{font-size:14px}}';

  var hd=null;
  function topOffset(gap){
    gap=gap||0;
    if(!hd) return gap;
    var b=hd.getBoundingClientRect().bottom;
    var sb=document.getElementById('fx-secbar');
    var extra=0;
    if(sb && window.innerWidth<=1120 && getComputedStyle(sb).display!=='none') extra=sb.offsetHeight||0;
    return b>0?Math.round(b+extra):gap;
  }

  /* تثبيت عنصر موجود (شريط بحث الصفحة نفسه) */
  function stickExisting(el){
    var ph=document.createElement('div'); ph.className='ats-ph';
    el.parentNode.insertBefore(ph,el);
    var base=el.getAttribute('style')||'';
    function placeBack(){var wrap=el.parentNode;if(!wrap)return;var bk=document.querySelector('.hg-back');if(!bk)return;if(wrap.contains(bk)&&!bk.parentNode.isSameNode(wrap)){wrap.insertBefore(bk,wrap.firstChild);}wrap.classList.toggle('has-back',wrap.contains(bk));}
    [0,250,700,1400,2400,3800].forEach(function(t){setTimeout(placeBack,t)});
    var fixed=false;
    function run(){placeBack();
      var top=topOffset(0);
      document.documentElement.style.setProperty('--ats-top',top+'px');
      var nat=fixed?ph.getBoundingClientRect().top:el.getBoundingClientRect().top;
      if(!fixed && nat<top){
        ph.style.height=el.offsetHeight+'px'; ph.style.display='block';
        el.setAttribute('data-ats','1');
        el.style.cssText=base+';position:fixed!important;top:'+top+'px!important;left:0!important;right:0!important;width:auto!important;max-width:none!important;margin:0!important;padding:6px 12px!important;border-radius:0!important;border:0!important;border-bottom:1px solid rgba(255,255,255,.14)!important;background:rgba(6,22,16,.90)!important;-webkit-backdrop-filter:blur(14px) saturate(1.1)!important;backdrop-filter:blur(14px) saturate(1.1)!important;z-index:880!important;box-shadow:0 10px 24px -20px rgba(0,0,0,.7)!important';
        fixed=true;
      } else if(fixed && nat>=top){
        el.style.cssText=base; ph.style.display='none'; ph.style.height='0px';
        fixed=false;
      } else if(fixed){
        el.style.top=top+'px';
      }
    }
    var tick=false;
    function onScroll(){ if(!tick){ tick=true; (window.requestAnimationFrame||function(f){setTimeout(f,16)})(function(){tick=false;run();}); } }
    window.addEventListener('scroll',onScroll,{passive:true});
    window.addEventListener('resize',onScroll);
    window.addEventListener('load',run);
    setTimeout(run,60);
  }

  function inject(){
    if(document.querySelector('.ats-wrap')) return;
    hd=document.querySelector('header.hg');

    /* لو الصفحة فيها شريط بحث في الهيرو، نثبّته هو بدل ما نكرّر */
    var existing=document.querySelector('.cp-search, .hp-searchwrap, .cc-topwrap');
    if(existing){ stickExisting(existing); return; }

    var host=document.querySelector('.aghero')||document.querySelector('.ph-hero')||document.querySelector('.page-hero')||document.querySelector('header')||document.querySelector('.topbar')||document.querySelector('main')||document.body;
    var style=document.createElement('style'); style.textContent=CSS; document.head.appendChild(style);
    var wrap=document.createElement('div'); wrap.className='ats-wrap';
    wrap.innerHTML='<div class="ats-card"><p class="ats-lbl">دوّر في مكتبة أجروتك</p><div class="ats-f">'
      +'<span class="ats-ic" aria-hidden="true">⌕</span>'
      +'<input id="ats-q" type="search" inputmode="search" autocomplete="off" spellcheck="false" placeholder="اسم محصول أو مرض أو حشرة" aria-label="بحث في المكتبة">'
      +'<button type="button" class="ats-x" id="ats-x" aria-label="مسح">×</button>'
      +'<a class="ats-go" id="ats-go" href="library.html">ابحث</a></div></div>'
      +'<div class="ats-box" id="ats-box" hidden><div id="ats-res"></div><p class="ats-st" id="ats-st" style="margin:6px 8px;font-size:12px">اكتب حرفين على الأقل — عربي أو إنجليزي.</p></div>';
    if(host.parentNode) host.parentNode.insertBefore(wrap,host.nextSibling); else document.body.insertBefore(wrap,document.body.firstChild);

    /* شريط البحث تحت الهيدر على طول (مش جوه الهيرو) */
    var heroEl=null, inHero=false;
    if(hd){ var anchorEl=hd.closest('.shell-top')||hd;
      if(anchorEl&&anchorEl.parentNode){ anchorEl.parentNode.insertBefore(wrap,anchorEl.nextSibling); } }
    /* زر الرجوع على يمين شريط البحث */
    var bk=document.querySelector('.hg-back');
    if(bk){ bk.classList.add('ats-back'); wrap.insertBefore(bk,wrap.firstChild); }

    var ph=document.createElement('div'); ph.className='ats-ph';
    if(wrap.parentNode) wrap.parentNode.insertBefore(ph,wrap);
    function hoist(){
      var chips=document.querySelector('.pro-chips');
      if(!chips||!wrap.parentNode||chips.parentNode!==wrap.parentNode) return;
      var pos=chips.compareDocumentPosition(wrap);
      if(pos & Node.DOCUMENT_POSITION_FOLLOWING){ wrap.parentNode.insertBefore(wrap,chips); wrap.parentNode.insertBefore(ph,chips); }
    }
    setTimeout(hoist,400); setTimeout(hoist,900); setTimeout(hoist,1600);

    var fixed=false;
    function run(){
      if(inHero){ ph.style.display='none'; ph.style.height='0px'; wrap.classList.remove('fixed'); return; }
      var top=topOffset();
      document.documentElement.style.setProperty('--ats-top',top+'px');
      var nat=fixed?ph.getBoundingClientRect().top:wrap.getBoundingClientRect().top;
      if(!fixed && nat<top){
        ph.style.height=(wrap.offsetHeight||52)+'px'; ph.style.display='block';
        wrap.classList.add('fixed'); fixed=true;
      } else if(fixed && nat>=top){
        wrap.classList.remove('fixed'); ph.style.display='none'; ph.style.height='0px'; fixed=false;
      }
    }
    var tick=false;
    function onScroll(){ if(!tick){ tick=true; (window.requestAnimationFrame||function(f){setTimeout(f,16)})(function(){tick=false;run();}); } }
    window.addEventListener('scroll',onScroll,{passive:true});
    window.addEventListener('resize',onScroll);
    window.addEventListener('load',run);
    setTimeout(run,60);

    var q=document.getElementById('ats-q'), box=document.getElementById('ats-box'), res=document.getElementById('ats-res'),
        st=document.getElementById('ats-st'), go=document.getElementById('ats-go'), clr=document.getElementById('ats-x');
    function sync(){ if(clr) clr.className='ats-x'+(q.value.trim()?' on':''); }
    q.addEventListener('input',sync); sync();
    clr.addEventListener('click',function(){ q.value=''; box.hidden=true; sync(); q.focus(); });
    var TARGET=window.ATS_TARGET||'library.html?q=';
    function submit(e){ var v=(q.value||'').trim(); if(!v){ if(e)e.preventDefault(); q.focus(); return; } go.href=TARGET+encodeURIComponent(v); if(e)e.preventDefault(); location.href=go.href; }
    go.addEventListener('click',submit);
    q.addEventListener('keydown',function(e){ if(e.key==='Enter') submit(e); });
    if(window.AgroSearch){ try{ window.AgroSearch.bindSearch({input:q,status:st,results:res,box:box,hint:'اكتب حرفين على الأقل — عربي أو إنجليزي.',prefill:''}); }catch(e){} }
  }

  ready(inject);
})();

/* ===== إحصاءات Google (GA4) — مجانية بدون إعلانات: بتعدّ الزوار والزيارات ===== */
(function(){
  window.dataLayer=window.dataLayer||[];
  window.gtag=window.gtag||function(){window.dataLayer.push(arguments);};
  function L(){ if(window.__agroGA) return; window.__agroGA=1;
    var s=document.createElement('script');
    s.async=true; s.src='https://www.googletagmanager.com/gtag/js?id=G-J0T9DHT8CJ';
    document.head.appendChild(s);
    gtag('js', new Date());
    gtag('config', 'G-J0T9DHT8CJ');
  }
  ['scroll','pointerdown','keydown','touchstart'].forEach(function(e){window.addEventListener(e,L,{once:true,passive:true});});
  setTimeout(L,4000);
})();

;
/* js/dis-read.js */
/* أجروتك — تقسيم نص الأعراض في كروت الأمراض لسطور مقروءة */
(function(){
  'use strict';

  function sectionBg(){
    var sec=document.querySelector('#all-amrad');
    if(!sec||sec.getAttribute('data-bg')==='1') return;
    var img=document.querySelector('.aghero-bg img')||document.querySelector('.aghero img');
    if(!img) return;
    var src=img.currentSrc||img.getAttribute('src')||'';
    if(!src) return;
    sec.setAttribute('data-bg','1');
    sec.style.setProperty('background-image','url("'+src+'")','important');
    sec.style.setProperty('background-size','cover','important');
    sec.style.setProperty('background-position','center','important');
    sec.style.setProperty('background-repeat','no-repeat','important');
    sec.style.setProperty('background-attachment','fixed','important');
    if(!sec.querySelector('.dis-bg-shade')){
      var ov=document.createElement('div'); ov.className='dis-bg-shade'; sec.insertBefore(ov,sec.firstChild);
    }
  }

  function run(){
    var rows=document.querySelectorAll('.ct-rows .ct-body');
    for(var i=0;i<rows.length;i++){
      var body=rows[i];
      if(body.getAttribute('data-dis')==='1') continue;
      var ps=body.querySelectorAll('p');
      for(var j=0;j<ps.length;j++){
        var p=ps[j];
        if(p.className && p.className.indexOf('am-src')>-1) continue;
        var t=(p.textContent||'').trim();
        if(t.length<45 || t.indexOf('،')<0) continue;
        var parts=t.split('،').map(function(x){return x.trim()}).filter(function(x){return x.length>1});
        if(parts.length<2) continue;
        var ul=document.createElement('ul'); ul.className='dis-lines';
        for(var k=0;k<parts.length;k++){ var li=document.createElement('li'); li.textContent=parts[k]; ul.appendChild(li); }
        p.parentNode.replaceChild(ul,p);
        break;
      }
      body.setAttribute('data-dis','1');
    }
  }
  function all(){run();sectionBg();}
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',all); else all();
  setTimeout(all,1200); setTimeout(all,3000);
})();
