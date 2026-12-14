/* AgroTech listing: filters, sort, pagination. Data comes from window.LS_DATA (real site data). */
(function(){
  var D = window.LS_DATA || [];
  var PER = 12, page = 1, view = 'grid';
  var st = { type: [], crop: [], phi: [], q: '', sort: 'crop' };

  var $ = function(s){ return document.querySelector(s); };
  var grid = $('#ls-grid'), pager = $('#ls-pager'), countEl = $('#ls-count'), chipsEl = $('#ls-chips');

  var AR = ['٠','١','٢','٣','٤','٥','٦','٧','٨','٩'];
  function ar(n){ return String(n).replace(/[0-9]/g, function(d){ return AR[+d]; }); }

  function phiBucket(p){
    if (p === null || p === undefined) return null;
    if (p < 7) return '0-7';
    if (p < 14) return '7-14';
    if (p < 30) return '14-30';
    return '30-999';
  }

  function match(r){
    if (st.type.length && st.type.indexOf(r.t) < 0) return false;
    if (st.crop.length && st.crop.indexOf(r.c) < 0) return false;
    if (st.phi.length && st.phi.indexOf(phiBucket(r.ph)) < 0) return false;
    if (st.q){
      var q = st.q.trim();
      if (q && (r.n + ' ' + r.c + ' ' + r.t).indexOf(q) < 0) return false;
    }
    return true;
  }

  function sortRows(rows){
    var a = rows.slice();
    if (st.sort === 'name') a.sort(function(x,y){ return x.n.localeCompare(y.n, 'ar'); });
    else if (st.sort === 'phi') a.sort(function(x,y){ return (x.ph===null?9999:x.ph) - (y.ph===null?9999:y.ph); });
    else if (st.sort === 'prod') a.sort(function(x,y){ return y.p - x.p; });
    else a.sort(function(x,y){ return x.c.localeCompare(y.c, 'ar') || x.n.localeCompare(y.n, 'ar'); });
    return a;
  }

  function card(r){
    var phi = (r.ph === null || r.ph === undefined) ? '' : 'أقصر فترة أمان ' + ar(r.ph) + ' يوم';
    var bdgCls = r.t === 'فطري' ? '' : (r.t === 'حشري' || r.t === 'أكاروسي') ? ' or' : '';
    var href = r.h || 'amrad.html';
    return '<a class="ls-card" href="' + href + '">' +
      '<div class="imgwrap"><span class="bdg' + bdgCls + '">' + r.t + '</span>' +
      '<img loading="lazy" src="' + r.i + '" alt="' + r.n + ' — ' + r.c + '"></div>' +
      '<div class="in">' +
        '<span class="kick">' + r.c + ' · ' + r.t + '</span>' +
        '<b class="nm">' + r.n + '</b>' +
        '<span class="meta">' + (r.p ? ar(r.p) + ' مستحضر مسجّل' : 'من غير مستحضرات مسجّلة') + '</span>' +
        '<span class="foot"><span class="phi">' + phi + '</span><span class="add">←</span></span>' +
      '</div></a>';
  }

  function render(){
    var rows = sortRows(D.filter(match));
    var pages = Math.max(1, Math.ceil(rows.length / PER));
    if (page > pages) page = pages;
    var start = (page - 1) * PER;
    var slice = rows.slice(start, start + PER);

    countEl.textContent = rows.length
      ? 'عرض ' + ar(start + 1) + '–' + ar(Math.min(start + PER, rows.length)) + ' من ' + ar(rows.length)
      : 'مفيش نتائج';

    grid.className = 'ls-grid' + (view === 'list' ? ' list' : '');
    grid.innerHTML = slice.length ? slice.map(card).join('') : '<div class="ls-empty">مفيش نتائج مطابقة للفلاتر دي. جرّب تشيل فلتر أو تمسح الكل.</div>';

    var p = ['<button data-p="prev" ' + (page === 1 ? 'disabled' : '') + '>السابق</button>'];
    var win = [];
    for (var i = 1; i <= pages; i++){
      if (i === 1 || i === pages || Math.abs(i - page) <= 1) win.push(i);
      else if (win[win.length - 1] !== '…') win.push('…');
    }
    win.forEach(function(i){
      if (i === '…') p.push('<button disabled>…</button>');
      else p.push('<button data-p="' + i + '" class="' + (i === page ? 'on' : '') + '">' + ar(i) + '</button>');
    });
    p.push('<button data-p="next" ' + (page === pages ? 'disabled' : '') + '>التالي</button>');
    pager.innerHTML = pages > 1 ? p.join('') : '';

    renderChips();
  }

  function renderChips(){
    var out = [];
    st.type.forEach(function(v){ out.push(chip(v, 'type')); });
    st.crop.forEach(function(v){ out.push(chip(v, 'crop')); });
    var phiLabel = {'0-7':'فترة أمان أقل من أسبوع','7-14':'فترة أمان من أسبوع لأسبوعين','14-30':'فترة أمان من أسبوعين لشهر','30-999':'فترة أمان أكثر من شهر'};
    st.phi.forEach(function(v){ out.push(chip(phiLabel[v] || v, 'phi', v)); });
    if (st.q) out.push(chip('بحث: ' + st.q, 'q'));
    if (out.length) out.push('<button class="chip clear" id="ls-clear2">مسح الكل</button>');
    chipsEl.innerHTML = out.join('');
  }

  function chip(label, kind, val){
    return '<span class="chip">' + label + '<button data-x="' + kind + '" data-v="' + (val || label) + '">×</button></span>';
  }

  document.querySelectorAll('[data-f]').forEach(function(cb){
    cb.addEventListener('change', function(){
      var f = cb.getAttribute('data-f'), v = cb.value, arr = st[f];
      var i = arr.indexOf(v);
      if (cb.checked && i < 0) arr.push(v);
      if (!cb.checked && i >= 0) arr.splice(i, 1);
      page = 1; render();
    });
  });

  $('#ls-q').addEventListener('input', function(e){ st.q = e.target.value; page = 1; render(); });
  $('#ls-sort').addEventListener('change', function(e){ st.sort = e.target.value; page = 1; render(); });

  document.querySelectorAll('.ls-view button').forEach(function(b){
    b.addEventListener('click', function(){
      document.querySelectorAll('.ls-view button').forEach(function(x){ x.classList.remove('on'); });
      b.classList.add('on'); view = b.getAttribute('data-view'); render();
    });
  });

  pager.addEventListener('click', function(e){
    var b = e.target.closest('button[data-p]'); if (!b) return;
    var v = b.getAttribute('data-p');
    if (v === 'prev') page = Math.max(1, page - 1);
    else if (v === 'next') page = page + 1;
    else page = +v;
    render();
    window.scrollTo({ top: 0, behavior: 'smooth' });
  });

  chipsEl.addEventListener('click', function(e){
    var b = e.target.closest('button'); if (!b) return;
    if (b.id === 'ls-clear2') return clearAll();
    var kind = b.getAttribute('data-x'), v = b.getAttribute('data-v');
    if (kind === 'q'){ st.q = ''; $('#ls-q').value = ''; }
    else {
      var arr = st[kind]; var i = arr.indexOf(v); if (i >= 0) arr.splice(i, 1);
      document.querySelectorAll('[data-f="' + kind + '"]').forEach(function(cb){ if (cb.value === v) cb.checked = false; });
    }
    page = 1; render();
  });

  function clearAll(){
    st.type = []; st.crop = []; st.phi = []; st.q = '';
    $('#ls-q').value = '';
    document.querySelectorAll('[data-f]').forEach(function(cb){ cb.checked = false; });
    page = 1; render();
  }
  $('#ls-clear').addEventListener('click', clearAll);
  var fb = document.getElementById('ls-fbtn');
  if (fb) fb.addEventListener('click', function(){
    document.body.classList.toggle('showf');
    fb.textContent = document.body.classList.contains('showf') ? '✕ قفل الفلترة' : '☰ فلترة';
  });

  render();
})();
