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
  function norm(s) {
    return (s || '').replace(/[\u064B-\u0652\u0640]/g, '').replace(/[\u0623\u0625\u0622]/g, '\u0627')
      .replace(/\u0649/g, '\u064A').replace(/\u0629/g, '\u0647').replace(/\s+/g, ' ').trim();
  }
  function whyOf(name) {
    return WHY[norm(name)] === 'notfound'
      ? '<span class="am-noimg-why notfound">مفيش صورة مطابقة</span>'
      : '<span class="am-noimg-why searching">تحت البحث</span>';
  }

  function cardHTML(c) {
    var h = '<article class="fg-card" data-name="' + esc(c.name) + '" data-crop="' + esc(c.crop) + '">';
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
    if (_c0) h += '<p class="fg-src am-src">' + esc(_c0) + '</p>';
    h += '<div class="fg-body"><h2>' + esc(c.name) + '</h2><div class="fg-meta">' +
      '<span class="fg-badge crop">' + esc(c.crop) + '</span>' +
      '<span class="fg-badge kind">' + esc(c.kind) + '</span></div>';
    if (!ims.length) h += whyOf(c.name);
    if (c.en) h += '<p class="fg-en" style="font-size:12px;color:#5a6b62;margin:2px 0 6px">' + esc(c.en) + '</p>';
    if (c.symptoms) h += '<h3>الأعراض</h3><p>' + esc(c.symptoms) + '</p>';
    if (c.fruit) h += '<h3>على الثمرة</h3><p>' + esc(c.fruit) + '</p>';
    if (c.diff) h += '<h3>الفرق عن الشبيه</h3><p>' + esc(c.diff) + '</p>';
    if (c.control) h += '<h3>المكافحة</h3><p>' + esc(c.control) + '</p>';
    var acts = c.actives || [];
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
    var mats = (c.materials || []).filter(function (m) { return m && typeof m === 'object'; });
    if (mats.length) {
      h += '<h3>المواد المضافة</h3><table class="fg-table"><thead><tr><th>الاسم</th><th>المحتوى</th><th>الاستخدام</th></tr></thead><tbody>' +
        mats.map(function (m) {
          return '<tr><td>' + esc(m.name) + '</td><td>' + esc(m.content) + '</td><td>' + esc(m.use) + '</td></tr>';
        }).join('') + '</tbody></table>';
    }
    if (c.note) h += '<p class="fg-note">' + esc(c.note) + '</p>';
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
    picker = document.getElementById('am-pick');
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

    [].slice.call(picker.querySelectorAll('.am-pick')).forEach(function (b) {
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
      [].slice.call(picker.querySelectorAll('.am-pick')).forEach(function (b) {
        var n = map[b.getAttribute('data-crop')];
        var ct = b.querySelector('.ct');
        if (n && ct) ct.textContent = n;
      });
      var qs = new URLSearchParams(location.search);
      var wantCrop = qs.get('crop');
      if (wantCrop) {
        var pb = [].slice.call(picker.querySelectorAll('.am-pick')).filter(function (b) {
          return b.getAttribute('data-key') === wantCrop;
        })[0];
        if (pb) { open(pb.getAttribute('data-crop'), wantCrop); if (qs.get('noimg') === '1') { state.noimg = true; render(); } }
      }
      var line = document.getElementById('am-total');
      if (line) line.textContent = 'اختار المحصول — ' + (idx.crops ? idx.crops.length : '') + ' محصول — ' + total + ' كارت مرض';
    }).catch(function () {});

  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot); else boot();
})();
