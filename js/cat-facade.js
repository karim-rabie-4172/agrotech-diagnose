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
  function diseases() {
    var box = document.querySelector('.di-sec');
    if (!box) return false;
    var host = box.parentNode;
    var secs = [].slice.call(host.querySelectorAll('.di-sec'));
    var kinds = {};
    secs.forEach(function (s) {
      [].forEach.call(s.querySelectorAll('.di-kind'), function (k) {
        var t = txt(k);
        if (t && t !== '—') kinds[t] = (kinds[t] || 0) + 1;
      });
    });
    var labels = Object.keys(kinds).map(function (k) { return { k: k, label: k, count: kinds[k] }; });
    var bar = buildBar(labels, function (kind) {
      secs.forEach(function (s) {
        var hit = [].some.call(s.querySelectorAll('.di-kind'), function (k) { return txt(k) === kind; });
        s.hidden = !hit;
        if (hit) {
          var btn = s.querySelector('.di-btn'), panel = s.querySelector('.lib-panel');
          if (btn && panel) { btn.setAttribute('aria-expanded', 'true'); panel.hidden = false; s.classList.add('open'); }
        }
      });
    });
    secs.forEach(function (s) { s.hidden = true; });
    host.insertBefore(bar, host.firstChild);
    var hint = document.createElement('p');
    hint.className = 'catf-hint';
    hint.textContent = 'اختار نوع الإصابة من الأزرار فوق عشان تشوف الأمراض والآفات.';
    host.insertBefore(hint, bar.nextSibling);
    return true;
  }

  /* ===== صفحات المكتبة والمعرض والمقالات: تصفية بالكارت ===== */
  function cards(sel, tagSel, hintText) {
    var items = [].slice.call(document.querySelectorAll(sel));
    if (!items.length) return false;
    var tags = {};
    items.forEach(function (c) {
      var t = txt(c.querySelector(tagSel));
      if (t) tags[t] = (tags[t] || 0) + 1;
    });
    var labels = Object.keys(tags).map(function (t) { return { k: t, label: t, count: tags[t] }; });
    if (!labels.length) return false;
    var host = items[0].closest('.wrap') || items[0].parentNode;
    var bar = buildBar(labels, function (tag) {
      items.forEach(function (c) { c.hidden = (txt(c.querySelector(tagSel)) !== tag); });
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

  function run() {
    if (document.body.hasAttribute('data-catf-diseases')) { diseases(); return; }
    if (document.body.hasAttribute('data-catf-library')) {
      cards('.lib-card', '.tag', 'اختار نوع الملف من الأزرار فوق عشان تشوف الكروت.');
    }
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function () { setTimeout(run, 400); });
  else setTimeout(run, 400);
})();
