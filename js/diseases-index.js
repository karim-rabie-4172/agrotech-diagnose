/* v534: فهرس الأمراض والآفات — كل محصول زرار، وجوّه كل أمراضه وآفاته بالمواد الفعالة */
(function () {
  var box = document.getElementById('di-list');
  if (!box) return;
  var status = document.getElementById('di-status');
  var search = document.getElementById('di-q');
  var DATA = null;

  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }

  function kindClass(k) {
    if (k === 'فطري') return 'di-k-fungi';
    if (k === 'حشري') return 'di-k-insect';
    if (k === 'نيماتودي') return 'di-k-nema';
    if (k === 'أكاروسي') return 'di-k-mite';
    if (k === 'بكتيري') return 'di-k-bact';
    if (k === 'فيروسي') return 'di-k-virus';
    return 'di-k-none';
  }

  function card(it) {
    var h = '<div class="di-card">';
    h += '<div class="di-top">';
    h += it.href
      ? '<a class="di-name" href="' + esc(it.href) + '">' + esc(it.name) + '</a>'
      : '<span class="di-name">' + esc(it.name) + '</span>';
    h += '<span class="di-kind ' + kindClass(it.kind) + '">' + esc(it.kind || '—') + '</span>';
    h += '</div>';
    if (it.desc) h += '<p class="di-desc">' + esc(it.desc) + '</p>';
    if (it.actives && it.actives.length) {
      h += '<div class="di-acts">';
      it.actives.forEach(function (a) {
        var ar = a.ar ? '<b>' + esc(a.ar) + '</b>' : '';
        var en = a.en ? '<i dir="ltr">' + esc(a.en) + '</i>' : '';
        h += '<span class="di-act">' + (ar && en ? ar + ' · ' + en : (ar || en)) + '</span>';
      });
      h += '</div>';
    } else {
      h += '<div class="di-na">المواد الفعالة: غير متوفر في البيانات</div>';
    }
    if (it.trades && it.trades.length) {
      h += '<div class="di-tr"><b>الأسماء التجارية:</b> ' + it.trades.map(esc).join(' · ') + '</div>';
    }
    if (it.rate) h += '<div class="di-rate"><b>المعدل:</b> ' + esc(it.rate) + '</div>';
    h += '</div>';
    return h;
  }

  function cropBlock(c, i) {
    var h = '<div class="di-sec">';
    h += '<button type="button" class="lib-btn di-btn" aria-expanded="false">'
      + '<span class="lib-btn-lbl">' + esc(c.name) + '</span>'
      + '<span class="di-count">' + c.items.length + '</span>'
      + '<span class="lib-chev" aria-hidden="true">▾</span></button>';
    h += '<div class="lib-panel" hidden>';
    h += c.items.map(card).join('');
    h += '</div></div>';
    return h;
  }

  function render(list) {
    box.innerHTML = list.map(cropBlock).join('');
    if (status) {
      status.hidden = !list.length;
      status.textContent = list.length ? ('عدد المحاصيل: ' + list.length) : 'مفيش محصول بالاسم ده.';
    }
  }

  function boot() {
    fetch('data/diseases-index.json?v=534').then(function (r) { return r.json(); }).then(function (d) {
      DATA = d;
      render(d.crops);
      box.addEventListener('click', function (e) {
        var b = e.target.closest && e.target.closest('.di-btn');
        if (!b) return;
        var p = b.nextElementSibling;
        var open = p.hidden;
        p.hidden = !open;
        b.setAttribute('aria-expanded', open ? 'true' : 'false');
        b.classList.toggle('is-open', open);
      });
      if (search) {
        search.addEventListener('input', function () {
          var q = search.value.trim();
          if (!q) { render(DATA.crops); return; }
          var out = DATA.crops.filter(function (c) {
            if (c.name.indexOf(q) >= 0) return true;
            return c.items.some(function (it) { return it.name.indexOf(q) >= 0; });
          });
          render(out);
        });
      }
      var hash = (location.hash || '').slice(1);
      if (hash) {
        var el = document.getElementById(hash);
        if (el) el.scrollIntoView({ block: 'start' });
      }
    }).catch(function () {
      box.innerHTML = '<p style="color:#8a2b2b">مش قادر أحمّل بيانات الفهرس. جرّب تحديث الصفحة.</p>';
    });
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})();
