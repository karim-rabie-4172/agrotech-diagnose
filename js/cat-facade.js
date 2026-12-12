/* نظام الأزرار للفهارس: الصفحة تبدأ بأزرار تصنيف، ومفيش محتوى مفرود قبل ما تختار. */
(function () {
  if (window.__agroCatFacade) return;
  window.__agroCatFacade = 1;

  function txt(el) { return (el && el.textContent || '').trim(); }

  function buildBar(labels, onPick, extraHtml) {
    var bar = document.createElement('div');
    bar.className = 'catf-bar';
    bar.setAttribute('role', 'tablist');
    bar.innerHTML = labels.map(function (l) {
      return '<button type="button" class="catf-btn" data-k="' + l.k + '" aria-pressed="false">'
        + l.label + '<i>' + l.count + '</i></button>';
    }).join('') + (extraHtml || '');
    var st = document.createElement('style');
    st.textContent = '.catf-bar{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:14px 0 12px}'
      + '@media(min-width:700px){.catf-bar{grid-template-columns:repeat(4,1fr)}}'
      + '.catf-btn{display:flex;align-items:center;justify-content:center;gap:7px;min-height:50px;border:1.5px solid #dcd7c6;'
      + 'background:#fff;color:#0b2e22;font-family:inherit;font-size:14px;font-weight:900;border-radius:14px;padding:9px 8px;cursor:pointer;line-height:1.3}'
      + '.catf-btn i{font-style:normal;background:#eee7d5;color:#6b5a2a;border-radius:999px;padding:1px 8px;font-size:12px}'
      + '.catf-btn[aria-pressed="true"]{background:#0b2e22;border-color:#0b2e22;color:#f4e4b6}'
      + '.catf-btn[aria-pressed="true"] i{background:#c8a24a;color:#1d1503}'
      + '.catf-hint{margin:0 0 16px;color:#6b7a70;font-size:13px;font-weight:700;text-align:center}';
    document.head.appendChild(st);
    bar.addEventListener('click', function (e) {
      var b = e.target.closest('.catf-btn');
      if (!b) return;
      [].forEach.call(bar.querySelectorAll('.catf-btn'), function (x) {
        x.setAttribute('aria-pressed', x === b ? 'true' : 'false');
      });
      onPick(b.getAttribute('data-k'));
      var hint = document.querySelector('.catf-hint');
      if (hint) hint.hidden = true;
    });
    return bar;
  }

  /* ===== صفحة فهرس الأمراض ===== */
  function canonKind(raw) {
    var t = (raw || '').replace(/\s+/g, '');
    if (t.indexOf('فطر') > -1) return 'فطري';
    if (t.indexOf('بكتير') > -1) return 'بكتيري';
    if (t.indexOf('فيروس') > -1) return 'فيروسي';
    if (t.indexOf('حشر') > -1) return 'حشري';
    if (t.indexOf('كاروس') > -1) return 'أكاروسي';
    if (t.indexOf('نيماتو') > -1) return 'نيماتودا';
    if (!t || t === '—') return '';
    return 'أخرى';
  }

  function diseases() {
    var first = document.querySelector('.di-sec');
    if (!first) return false;
    var host = first.parentNode;
    var secs = [].slice.call(host.querySelectorAll('.di-sec'));
    var kinds = {};
    secs.forEach(function (s) {
      [].forEach.call(s.querySelectorAll('.di-kind'), function (k) {
        var c = canonKind(txt(k));
        if (c) kinds[c] = (kinds[c] || 0) + 1;
      });
    });
    var labels = Object.keys(kinds).map(function (k) { return { k: k, label: k, count: kinds[k] }; });
    var cropSel = null, curKind = null;

    function apply() {
      secs.forEach(function (s) {
        var crop = txt(s.querySelector('.di-btn'));
        var okCrop = !cropSel || !cropSel.value || crop === cropSel.value;
        var hit = false;
        if (curKind) {
          hit = [].some.call(s.querySelectorAll('.di-kind'), function (k) { return canonKind(txt(k)) === curKind; });
        }
        s.hidden = !(okCrop && hit);
        [].forEach.call(s.querySelectorAll('.di-card'), function (card) {
          var k = card.querySelector('.di-kind');
          card.hidden = !!(curKind && canonKind(txt(k)) !== curKind);
        });
        if (!s.hidden) {
          var btn = s.querySelector('.di-btn'), panel = s.querySelector('.lib-panel');
          if (btn && panel) { btn.setAttribute('aria-expanded', 'true'); panel.hidden = false; s.classList.add('open'); }
        }
      });
      var hint = document.querySelector('.catf-hint');
      if (hint) hint.hidden = !!curKind;
    }

    var bar = buildBar(labels, function (kind) { curKind = kind; apply(); });

    cropSel = document.createElement('select');
    cropSel.className = 'catf-sel';
    cropSel.setAttribute('aria-label', 'تصفية بالمحصول');
    cropSel.innerHTML = '<option value="">كل المحاصيل</option>' + secs.map(function (s) {
      var n = txt(s.querySelector('.di-btn'));
      return n ? '<option value="' + n + '">' + n + '</option>' : '';
    }).join('');
    cropSel.addEventListener('change', function () {
      if (!curKind) {
        // لو اختار محصول قبل النوع، نعرض كل أمراضه
        secs.forEach(function (s) {
          var ok = txt(s.querySelector('.di-btn')) === cropSel.value || !cropSel.value;
          s.hidden = !ok;
          if (ok) {
            var b = s.querySelector('.di-btn'), p = s.querySelector('.lib-panel');
            if (b && p) { b.setAttribute('aria-expanded', 'true'); p.hidden = false; }
          }
        });
        var h2 = document.querySelector('.catf-hint'); if (h2) h2.hidden = true;
        return;
      }
      apply();
    });
    var st = document.createElement('style');
    st.textContent = '.catf-sel{width:100%;min-height:48px;border:1.5px solid #dcd7c6;border-radius:14px;background:#fff;color:#0b2e22;'
      + 'font-family:inherit;font-size:14.5px;font-weight:800;padding:10px 12px;margin:0 0 14px}';
    document.head.appendChild(st);

    secs.forEach(function (s) { s.hidden = true; });
    host.insertBefore(bar, host.firstChild);
    host.insertBefore(cropSel, bar.nextSibling);
    var hint = document.createElement('p');
    hint.className = 'catf-hint';
    hint.textContent = 'اختار نوع الإصابة من الأزرار فوق، أو اختار محصول من القايمة.';
    host.insertBefore(hint, cropSel.nextSibling);
    return true;
  }

  /* ===== صفحات المكتبة والمعرض والمقالات: تصفية بالكارت ===== */
  function canonTag(raw) {
    var t = raw || '';
    if (t.indexOf('دليل') > -1) return 'دليل زراعة';
    if (t.indexOf('مبيد') > -1) return 'جدول مبيدات';
    if (t.indexOf('حشائش') > -1) return 'حشائش';
    if (t.indexOf('مرض') > -1 || t.indexOf('أمراض') > -1) return 'أمراض';
    if (t.indexOf('بطاق') > -1) return 'بطاقة الرش';
    if (t.indexOf('مرجع') > -1) return 'مراجع';
    return 'أمراض وحشائش المحاصيل';
  }

  function cards(sel, tagSel, hintText) {
    var items = [].slice.call(document.querySelectorAll(sel));
    if (!items.length) return false;
    var tags = {};
    items.forEach(function (c) {
      var t = canonTag(txt(c.querySelector(tagSel)));
      tags[t] = (tags[t] || 0) + 1;
    });
    var labels = Object.keys(tags).map(function (t) { return { k: t, label: t, count: tags[t] }; });
    if (!labels.length) return false;
    var host = items[0].closest('.wrap') || items[0].parentNode;
    var bar = buildBar(labels, function (tag) {
      items.forEach(function (c) { c.hidden = (canonTag(txt(c.querySelector(tagSel))) !== tag); });
      document.querySelectorAll('.lib-grid').forEach(function (g) {
        var vis = [].filter.call(g.children, function (c) { return !c.hidden; }).length;
        g.hidden = vis === 0;
      });
    });
    items.forEach(function (c) { c.hidden = true; });
    document.querySelectorAll('.lib-grid').forEach(function (g) { g.hidden = true; });
    host.insertBefore(bar, host.firstChild);
    var hint = document.createElement('p');
    hint.className = 'catf-hint';
    hint.textContent = hintText;
    host.insertBefore(hint, bar.nextSibling);
    return true;
  }

  /* ===== صفحة المكتبة: مجموعات المحاصيل مخفية لحد ما تختار نوع الملف ===== */
  function library() {
    var items = [].slice.call(document.querySelectorAll('.lib-card'));
    if (!items.length) return false;
    var groups = [].slice.call(document.querySelectorAll('.lib-btn')).map(function (b) {
      var panel = b.nextElementSibling;
      return { btn: b, panel: panel, head: panel ? panel.nextElementSibling : null };
    });
    var tags = {};
    items.forEach(function (c) {
      var t = canonTag(txt(c.querySelector('.tag')));
      tags[t] = (tags[t] || 0) + 1;
    });
    var labels = Object.keys(tags).map(function (t) { return { k: t, label: t, count: tags[t] }; });
    if (!labels.length) return false;
    var host = items[0].closest('.wrap') || items[0].parentNode;

    function hideGroups() {
      groups.forEach(function (g) {
        if (g.panel) g.panel.hidden = true;
        g.btn.hidden = true;
        if (g.head) g.head.hidden = true;
      });
    }

    function apply(tag) {
      items.forEach(function (c) {
        c.hidden = canonTag(txt(c.querySelector('.tag'))) !== tag;
      });
      groups.forEach(function (g) {
        var vis = g.panel ? [].filter.call(g.panel.querySelectorAll('.lib-card'), function (c) { return !c.hidden; }).length : 0;
        if (g.panel) g.panel.hidden = vis === 0;
        g.btn.hidden = vis === 0;
        if (g.head) g.head.hidden = vis === 0;
        if (vis) { g.btn.setAttribute('aria-expanded', 'true'); g.panel.classList.add('open'); }
      });
    }

    var bar = buildBar(labels, function (tag) { apply(tag); });
    items.forEach(function (c) { c.hidden = true; });
    hideGroups();
    host.insertBefore(bar, host.firstChild);
    var hint = document.createElement('p');
    hint.className = 'catf-hint';
    hint.textContent = 'اختار نوع الملف من الأزرار فوق عشان تشوف ملفات المكتبة.';
    host.insertBefore(hint, bar.nextSibling);
    return true;
  }

  /* ===== صفحة الصوتيات: أزرار الأقسام ===== */
  function audio() {
    var grid = document.querySelector('.audio-grid');
    if (!grid) return false;
    var secs = [], cur = null;
    [].slice.call(grid.children).forEach(function (k) {
      if (k.classList.contains('audio-sec')) {
        cur = { head: k, cards: [], label: txt(k.querySelector('h3')), count: txt(k.querySelector('.group-count')) };
        secs.push(cur);
      } else if (k.classList.contains('audio-card') && cur) {
        cur.cards.push(k);
      }
    });
    if (!secs.length) return false;
    var labels = secs.map(function (s) {
      var m = s.count.match(/\d+/);
      return { k: s.label, label: s.label, count: m ? m[0] : s.cards.length };
    });
    function hideAll() {
      secs.forEach(function (s) { s.head.hidden = true; s.cards.forEach(function (c) { c.hidden = true; }); });
    }
    var bar = buildBar(labels, function (tag) {
      secs.forEach(function (s) {
        var on = s.label === tag;
        s.head.hidden = !on;
        s.cards.forEach(function (c) { c.hidden = !on; });
      });
      var hint = document.querySelector('.catf-hint');
      if (hint) hint.hidden = true;
    });
    hideAll();
    grid.parentNode.insertBefore(bar, grid);
    var hint = document.createElement('p');
    hint.className = 'catf-hint';
    hint.textContent = 'اختار قسم من الأزرار فوق عشان تسمع المقاطع.';
    grid.parentNode.insertBefore(hint, bar.nextSibling);
    return true;
  }

  function run() {
    if (document.body.hasAttribute('data-catf-diseases')) { diseases(); return; }
    if (document.body.hasAttribute('data-catf-library')) { library(); return; }
    if (document.body.hasAttribute('data-catf-audio')) { audio(); return; }
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function () { setTimeout(run, 400); });
  else setTimeout(run, 400);
})();
