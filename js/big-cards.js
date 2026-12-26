/* v1: كروت كبيرة بالصور + سحب أفقي + سهم على الجناب + ترقيم تحت الكارت، من غير أرقام.
   بيحوّل أي قائمة صفوف (details.ct-row) لكاروسيل كروت، وتحت الكارت بيتعرض محتوى العنصر النشط. */
(function () {
  var AR = '٠١٢٣٤٥٦٧٨٩';
  var NUMWORD = /(?:·|—|–|-)\s*[0-9٠-٩]+\s*(?:بطاقة|بطاقات|صفحة|صفحات|ملف|ملفات|ميجا|ميجابايت)\s*/g;
  function ar(n) { return String(n).replace(/[0-9]/g, function (d) { return AR[+d]; }); }
  function stripNums(root) {
    if (!root) return;
    var w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, null), n, list = [];
    while ((n = w.nextNode())) { if (NUMWORD.test(n.nodeValue)) list.push(n); NUMWORD.lastIndex = 0; }
    for (var i = 0; i < list.length; i++) list[i].nodeValue = list[i].nodeValue.replace(NUMWORD, ' ').replace(/\s{2,}/g, ' ').replace(/^\s+|\s+$/g, '');
    var bs = root.querySelectorAll ? root.querySelectorAll('b.n') : [];
    for (var j = 0; j < bs.length; j++) if (bs[j].parentNode) bs[j].parentNode.removeChild(bs[j]);
    var txt = root.querySelectorAll ? root.querySelectorAll('a,span') : [];
    for (var k = 0; k < txt.length; k++) {
      if (/^\s*بطاقة تشخيص\s*$/.test(txt[k].textContent)) txt[k].textContent = 'بطاقات التشخيص';
    }
  }


  /* الصفحة فيها سكربت زجاج قديم بيفرض ستايل inline على أي عنصر شايل كلاس fx-*،
     فبنشيل الكلاسات دي من نسخة اللوح ونرجّع الصفوف زجاج واحد متسق. */
  function flat(node) {
    var all = [node].concat([].slice.call(node.querySelectorAll('*')));
    all.forEach(function (n) {
      if (!n.classList) return;
      [].slice.call(n.classList).forEach(function (c) { if (/^fx-/.test(c)) n.classList.remove(c); });
      n.style.setProperty('background', 'transparent', 'important');
      n.style.setProperty('background-image', 'none', 'important');
      n.style.setProperty('box-shadow', 'none', 'important');
      n.style.setProperty('backdrop-filter', 'none', 'important');
      n.style.setProperty('-webkit-backdrop-filter', 'none', 'important');
    });
    [].slice.call(node.querySelectorAll('.mi')).forEach(function (n) { n.style.setProperty('background', 'rgba(255,255,255,.14)', 'important'); });
  }
  function watch(node) {
    if (!window.MutationObserver) return;
    var mo = new MutationObserver(function () { if (node.querySelector('[class*="fx-"]')) flat(node); });
    mo.observe(node, { subtree: true, attributes: true, attributeFilter: ['class', 'style'] });
    setTimeout(function () { mo.disconnect(); }, 8000);
  }

  window.BIGCARDS = function (cfg) {
    var root = document.querySelector(cfg.root);
    if (!root) return;
    var rows = [].slice.call(root.querySelectorAll(cfg.item));
    if (rows.length < 2) return;

    var car = document.createElement('div'); car.className = 'bigcar';
    var track = document.createElement('div'); track.className = 'bigcar-track';
    var prev = document.createElement('button'); prev.type = 'button'; prev.className = 'bigcar-arrow'; prev.setAttribute('data-dir', 'prev'); prev.setAttribute('aria-label', 'السابق'); prev.textContent = '›';
    var next = document.createElement('button'); next.type = 'button'; next.className = 'bigcar-arrow'; next.setAttribute('data-dir', 'next'); next.setAttribute('aria-label', 'التالي'); next.textContent = '‹';
    var pager = document.createElement('div'); pager.className = 'bigcar-pager';
    var body = document.createElement('div'); body.className = 'bigcar-body';

    var cards = [], panels = [], btns = [];

    rows.forEach(function (row, i) {
      var t = row.querySelector('.ct-t b');
      var sub = row.querySelector('.ct-t i');
      var img = row.querySelector(cfg.imgSel || '.ct-body img');
      var name = (row.getAttribute('data-name') || (t ? t.textContent : '') || '').trim();

      var card = document.createElement('button');
      card.type = 'button'; card.className = 'bigcard'; card.setAttribute('data-i', i);
      card.setAttribute('data-name', name);
      var im = document.createElement('img');
      im.src = img ? img.getAttribute('src') : (cfg.fallbackImg || 'images/heroes/noimg-leaf-opt.jpg');
      im.alt = t ? t.textContent.trim() : '';
      im.loading = i > 2 ? 'lazy' : 'eager';
      var b = document.createElement('div'); b.className = 'bigcard-b';
      var h = document.createElement('h3'); h.textContent = t ? t.textContent.replace(/\s+/g, ' ').trim() : '';
      b.appendChild(h);
      if (sub) { var si = document.createElement('i'); si.textContent = sub.textContent.replace(/\s+/g, ' ').trim(); stripNums(si); b.appendChild(si); }
      var more = document.createElement('span'); more.className = 'bigcard-more'; more.textContent = 'عرض المزيد';
      b.appendChild(more);
      card.appendChild(im); card.appendChild(b);
      card.addEventListener('click', function (e) {
        var goBody = e.target && e.target.closest && e.target.closest('.bigcard-more');
        activate(i, !!goBody);
      });
      track.appendChild(card); cards.push(card);

      var panel = document.createElement('section'); panel.className = 'bigcard-panel'; panel.setAttribute('data-i', i);
      var ph = document.createElement('div'); ph.className = 'bigcard-panel-top';
      var pt = document.createElement('h3'); pt.textContent = t ? t.textContent.replace(/\s+/g, ' ').trim() : '';
      ph.appendChild(pt);
      if (sub) { var ps = document.createElement('i'); ps.textContent = sub.textContent.replace(/\s+/g, ' ').trim(); stripNums(ps); ph.appendChild(ps); }
      panel.appendChild(ph);
      var cb = row.querySelector('.ct-body');
      if (cb) {
        var cl = cb.cloneNode(true);
        [].slice.call(cl.querySelectorAll('img')).forEach(function (n) { if (n.parentNode) n.parentNode.removeChild(n); });
        stripNums(cl);
        flat(cl);
        watch(cl);
        panel.appendChild(cl);
      }
      body.appendChild(panel); panels.push(panel);
    });

    car.appendChild(prev); car.appendChild(track); car.appendChild(next); car.appendChild(pager);
    root.parentNode.insertBefore(car, root);
    car.parentNode.insertBefore(body, car.nextSibling);
    root.style.display = 'none';

    var WIN = 7;
    function drawPager(active) {
      pager.innerHTML = ''; btns = [];
      var n = cards.length;
      var start = 0, end = n;
      if (n > WIN) {
        start = Math.max(0, Math.min(active - Math.floor(WIN / 2), n - WIN));
        end = start + WIN;
      }
      for (var i = start; i < end; i++) {
        (function (i) {
          var b = document.createElement('button'); b.type = 'button';
          b.textContent = ar(i + 1); b.setAttribute('aria-label', 'كارت ' + (i + 1));
          if (i === active) b.classList.add('on');
          b.addEventListener('click', function () { goTo(i); });
          pager.appendChild(b); btns.push(b);
        })(i);
      }
    }

    var current = -1;
    drawPager(0);
    function goTo(i) {
      var t = cards[i]; if (!t) return;
      track.scrollTo({ left: t.offsetLeft - track.offsetLeft - (track.clientWidth - t.offsetWidth) / 2, behavior: 'smooth' });
    }
    function activate(i, scroll) {
      current = i;
      cards.forEach(function (c, j) { c.classList.toggle('on', j === i); });
      panels.forEach(function (p, j) { p.hidden = j !== i; });
      drawPager(i);
      prev.disabled = i <= 0; next.disabled = i >= cards.length - 1;
      if (scroll) {
        var y = body.getBoundingClientRect().top + window.pageYOffset - 70;
        window.scrollTo({ top: y, behavior: 'smooth' });
      }
    }
    function sync() {
      var c = track.scrollLeft + track.clientWidth / 2, best = 0, bd = 1e9;
      cards.forEach(function (it, i) {
        var center = it.offsetLeft - track.offsetLeft + it.offsetWidth / 2;
        var d = Math.abs(center - c); if (d < bd) { bd = d; best = i; }
      });
      if (best !== current) activate(best, false);
    }
    track.classList.add('ready');
    track.addEventListener('scroll', function () { requestAnimationFrame(sync); }, { passive: true });
    window.addEventListener('resize', function () { goTo(current); });
    prev.addEventListener('click', function () { goTo(Math.max(0, current - 1)); });
    next.addEventListener('click', function () { goTo(Math.min(cards.length - 1, current + 1)); });

    if (cfg.search) {
      var q = document.querySelector(cfg.search);
      if (q) q.addEventListener('input', function () {
        var v = q.value.trim();
        cards.forEach(function (c) {
          var m = !v || (c.getAttribute('data-name') || '').indexOf(v) > -1;
          c.classList.toggle('hide', !m);
        });
        if (v) { var first = cards.filter(function (c) { return !c.classList.contains('hide'); })[0]; if (first) goTo(cards.indexOf(first)); }
      });
    }
    activate(0, false);
  };
})();
