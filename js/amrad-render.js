/* اجرو تيك — يعرض كروت الأمراض من ملفات data/amrad/<key>.json على دفعات (٢٤ كارت) */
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
      : '<span class="am-noimg-why searching">تحت البحث</span>';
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
          '<b style="display:block;color:#2A6B2C;font-size:11px">' + esc(ims.length > 1 ? 'صورة ' + (n + 1) : 'مصدر الصورة') + '</b>';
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
