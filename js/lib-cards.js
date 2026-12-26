/* v1: المكتبة — أقسام الموقع كروت بصور في كاروسيل (سحب + سهم على الجناب + ترقيم)،
   ومحتوى القسم كروت بدل سطور أكورديون. مفيش حذف لأي محتوى أو لينك. */
(function () {
  var PHOTOS = {
    veg: 'images/heroes/tomato.jpg',
    field: 'images/heroes/wheat-opt.jpg',
    fruit: 'images/heroes/grape-opt.jpg',
    weeds: 'images/weeds/barnyardgrass.jpg',
    general: 'images/heroes/chem-lab.jpg',
    fert: 'images/nutrients/n.jpg',
    refs: 'images/heroes-sec/library.webp'
  };
  var LINES = {
    veg: 'أدلة زراعة وأمراض الخضار',
    field: 'أدلة المحاصيل الحقلية والبقوليات',
    fruit: 'أدلة الفاكهة والزراعات الدائمة',
    weeds: 'ملفات حشائش المحاصيل',
    general: 'أدلة المكافحة والإرشاد',
    fert: 'أدلة التغذية والأسمدة',
    refs: 'مراجع مجموعات المبيدات'
  };
  var AR = '٠١٢٣٤٥٦٧٨٩';
  var NUMRE = /(?:·|—|–|-)\s*[0-9٠-٩]+\s*(?:صفحة|صفحات|ملف|ملفات|ميجا|ميجابايت)\s*/g;

  function ar(n) { return String(n).replace(/[0-9]/g, function (d) { return AR[+d]; }); }

  function stripNums(root) {
    if (!root) return;
    var w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, null), n, list = [];
    while ((n = w.nextNode())) { if (NUMRE.test(n.nodeValue)) list.push(n); NUMRE.lastIndex = 0; }
    for (var i = 0; i < list.length; i++) {
      list[i].nodeValue = list[i].nodeValue.replace(NUMRE, ' ').replace(/\s{2,}/g, ' ').replace(/^\s+|\s+$/g, '');
    }
  }

  function toCard(row) {
    var art = document.createElement('article');
    art.className = 'libcard';
    if (row.id) art.id = row.id;
    var ph = document.createElement('div');
    ph.className = 'libcard-ph';
    var cover = row.querySelector('.lib-cover');
    var im = document.createElement('img');
    im.src = (cover && cover.getAttribute('src')) || 'images/heroes/noimg-leaf-opt.jpg';
    im.alt = '';
    im.loading = 'lazy';
    im.decoding = 'async';
    ph.appendChild(im);
    art.appendChild(ph);

    var bd = document.createElement('div');
    bd.className = 'libcard-b';
    var t = row.querySelector('.ct-t b');
    var tt = document.createElement('b');
    tt.className = 'libcard-t';
    tt.textContent = t ? t.textContent.replace(/\s+/g, ' ').trim() : '';
    bd.appendChild(tt);

    var sub = row.querySelector('.ct-t i');
    if (sub) {
      var sb = document.createElement('i');
      sb.className = 'libcard-sub';
      sb.textContent = sub.textContent.replace(/\s+/g, ' ').trim();
      stripNums(sb);
      bd.appendChild(sb);
    }
    var cb = row.querySelector('.ct-body');
    if (cb) {
      var cl = cb.cloneNode(true);
      [].slice.call(cl.querySelectorAll('.card-actions,img,svg')).forEach(function (n) { if (n.parentNode) n.parentNode.removeChild(n); });
      var html = cl.innerHTML.replace(/<br\s*\/?>/gi, ' ').replace(/<\/(span|div|b|i|p|li|strong|em)>/gi, ' ');
      var tmp = document.createElement('div');
      tmp.innerHTML = html;
      var desc = (tmp.textContent || '').replace(/\s+/g, ' ').replace(/^\s+|\s+$/g, '');
      if (desc) {
        var pp = document.createElement('p');
        pp.className = 'libcard-p';
        pp.textContent = desc;
        bd.appendChild(pp);
      }
    }
    var act = row.querySelector('.card-actions');
    if (act) {
      var ac = act.cloneNode(true);
      ac.className = 'libcard-a';
      stripNums(ac);
      bd.appendChild(ac);
    }
    art.appendChild(bd);
    return art;
  }

  function boot() {
    var wrap = document.querySelector('.library-page .wrap');
    if (!wrap) return;
    var heads = [].slice.call(wrap.querySelectorAll('.group-head'));
    if (!heads.length) return;

    var groups = heads.map(function (h) {
      var nodes = [], n = h.nextElementSibling;
      while (n && !(n.classList && n.classList.contains('group-head'))) { nodes.push(n); n = n.nextElementSibling; }
      var zips = [].slice.call(h.querySelectorAll('.zip-btn')).map(function (el) { return el.cloneNode(true); });
      return { id: h.id || '', title: h.querySelector('h3') ? h.querySelector('h3').textContent.replace(/\s+/g, ' ').trim() : '', zips: zips, nodes: nodes, head: h };
    });

    /* 1) الكاروسيل */
    var car = document.createElement('div');
    car.className = 'libcar';
    var track = document.createElement('div');
    track.className = 'libcar-track';
    track.setAttribute('data-libcar', '1');
    var btns = [];

    groups.forEach(function (g, i) {
      var c = document.createElement('button');
      c.type = 'button';
      c.className = 'libg';
      c.setAttribute('data-g', i);
      c.setAttribute('aria-label', g.title);
      var img = document.createElement('img');
      img.src = PHOTOS[g.id] || PHOTOS.veg;
      img.alt = '';
      if (i > 0) img.loading = 'lazy';
      var b = document.createElement('div');
      b.className = 'libg-b';
      var h3 = document.createElement('h3');
      h3.textContent = g.title;
      b.appendChild(h3);
      if (LINES[g.id]) { var it = document.createElement('i'); it.textContent = LINES[g.id]; b.appendChild(it); }
      var more = document.createElement('span');
      more.className = 'libg-more';
      more.textContent = 'عرض المزيد';
      b.appendChild(more);
      c.appendChild(img);
      c.appendChild(b);
      c.addEventListener('click', function (e) {
        var goContent = e.target && e.target.closest && e.target.closest('.libg-more');
        activate(i, !!goContent);
      });
      track.appendChild(c);
    });

    var prev = document.createElement('button');
    prev.type = 'button'; prev.className = 'libcar-arrow'; prev.setAttribute('data-dir', 'prev');
    prev.setAttribute('aria-label', 'السابق'); prev.textContent = '›';
    var next = document.createElement('button');
    next.type = 'button'; next.className = 'libcar-arrow'; next.setAttribute('data-dir', 'next');
    next.setAttribute('aria-label', 'التالي'); next.textContent = '‹';
    car.appendChild(prev); car.appendChild(track); car.appendChild(next);

    var pager = document.createElement('div');
    pager.className = 'libcar-pager';
    car.appendChild(pager);

    /* 2) محتوى الأقسام كروت */
    var body = document.createElement('div');
    body.className = 'libgroup';
    groups.forEach(function (g, i) {
      var sec = document.createElement('section');
      sec.className = 'libgroup-sec';
      sec.setAttribute('data-g', i);
      var top = document.createElement('div');
      top.className = 'libgroup-top';
      var t = document.createElement('h3');
      t.textContent = g.title;
      top.appendChild(t);
      if (g.zips.length) {
        var z = document.createElement('div');
        z.className = 'libgroup-zip';
        g.zips.forEach(function (el) { stripNums(el); z.appendChild(el); });
        top.appendChild(z);
      }
      sec.appendChild(top);
      g.nodes.forEach(function (nd) {
        if (nd.classList && nd.classList.contains('ct-rows')) {
          var grid = document.createElement('div');
          grid.className = 'libcards';
          [].slice.call(nd.querySelectorAll('.ct-row')).forEach(function (row) {
            grid.appendChild(toCard(row));
          });
          sec.appendChild(grid);
          if (nd.parentNode) nd.parentNode.removeChild(nd);
        } else {
          stripNums(nd);
          sec.appendChild(nd);
        }
      });
      body.appendChild(sec);
    });

    /* 3) تركيب في الصفحة */
    var anchor = groups[0].head;
    anchor.parentNode.insertBefore(car, anchor);
    car.parentNode.insertBefore(body, car.nextSibling);
    groups.forEach(function (g) { if (g.head.parentNode) g.head.parentNode.removeChild(g.head); });

    var items = [].slice.call(track.children);
    items.forEach(function (_, i) {
      var b = document.createElement('button');
      b.type = 'button';
      b.textContent = ar(i + 1);
      b.setAttribute('aria-label', 'قسم ' + (i + 1));
      b.addEventListener('click', function () { goTo(i); });
      pager.appendChild(b);
      btns.push(b);
    });

    function goTo(i) {
      var t = items[i];
      if (!t) return;
      track.scrollTo({ left: t.offsetLeft - track.offsetLeft - (track.clientWidth - t.offsetWidth) / 2, behavior: 'smooth' });
    }

    var current = -1;
    function activate(i, scroll) {
      current = i;
      items.forEach(function (it, j) { it.classList.toggle('on', j === i); });
      [].slice.call(body.children).forEach(function (s, j) { s.hidden = j !== i; });
      btns.forEach(function (b, j) { b.classList.toggle('on', j === i); });
      prev.disabled = i <= 0;
      next.disabled = i >= items.length - 1;
      if (scroll) {
        var y = body.getBoundingClientRect().top + window.pageYOffset - 70;
        window.scrollTo({ top: y, behavior: 'smooth' });
      }
    }

    function sync() {
      var c = track.scrollLeft + track.clientWidth / 2, best = 0, bd = 1e9;
      items.forEach(function (it, i) {
        var center = it.offsetLeft - track.offsetLeft + it.offsetWidth / 2;
        var d = Math.abs(center - c);
        if (d < bd) { bd = d; best = i; }
      });
      if (best !== current) activate(best, false);
    }

    track.classList.add('ready');
    track.addEventListener('scroll', function () { requestAnimationFrame(sync); }, { passive: true });
    window.addEventListener('resize', function () { goTo(current); });

    prev.addEventListener('click', function () { goTo(Math.max(0, current - 1)); });
    next.addEventListener('click', function () { goTo(Math.min(items.length - 1, current + 1)); });

    /* 4) لينكات فهرس القسم: تفتح القسم بتاعها الأول */
    body.addEventListener('click', function (e) {
      var a = e.target && e.target.closest ? e.target.closest('a[href^="#"]') : null;
      if (!a) return;
      var id = (a.getAttribute('href') || '').slice(1);
      if (!id) return;
      var target = document.getElementById(id);
      if (!target) return;
      var sec = target.closest('.libgroup-sec');
      if (sec) activate(+sec.getAttribute('data-g'), false);
      setTimeout(function () { target.scrollIntoView({ block: 'start', behavior: 'smooth' }); }, 60);
    });

    activate(0, false);
    var hash = (location.hash || '').slice(1);
    if (hash) {
      var el = document.getElementById(hash);
      if (el) {
        var s = el.closest('.libgroup-sec');
        if (s) activate(+s.getAttribute('data-g'), false);
      }
    }
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})();
