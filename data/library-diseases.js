/* chunked-v1 */
var DATA = [], NODATA = [], SRC = [];

function __norm(s){s=(s||'').toString();s=s.replace(/[\u064B-\u0652\u0670\u0640]/g,'');s=s.replace(/[\u0623\u0625\u0622\u0671]/g,'\u0627');s=s.replace(/\u0629/g,'\u0647');s=s.replace(/\u0649/g,'\u064A');s=s.replace(/\u0624/g,'\u0648');s=s.replace(/\u0626/g,'\u064A');s=s.replace(/\s+/g,' ').toLowerCase();return s.trim();}
var __idx = null, __loaded = {}, __allP = null, __moreP = null;
function __hindex(){ DATA.forEach(function(d){ if(!d._h) d._h = __norm(d.n+' '+d.c+' '+d.k+' '+d.sc+' '+(d.b||[]).join(' ')+' '+d.t); }); }
function __chunk(ck){
  if (__loaded[ck]) return __loaded[ck];
  __loaded[ck] = fetch('data/library-diseases/' + ck + '.json').then(function(r){ return r.json(); }).then(function(d){
    (d.d||[]).forEach(function(x){ DATA.push(x); });
    (d.n||[]).forEach(function(x){ NODATA.push(x); });
    __hindex();
    return d;
  }).catch(function(){ return {}; });
  return __loaded[ck];
}
function __loadNext(){
  if (__allP) return Promise.resolve();
  if (__moreP) return __moreP;
  var crops = (__idx && __idx.crops) || [], batch = [];
  for (var i = 0; i < crops.length && batch.length < 4; i++) {
    if (!__loaded[crops[i].ck]) batch.push(crops[i].ck);
  }
  if (!batch.length) return __loadAll();
  __moreP = Promise.all(batch.map(__chunk)).then(function(){ __moreP = null; });
  return __moreP;
}
function __loadAll(){
  if (__allP) return __allP;
  __allP = Promise.all((__idx.crops||[]).map(function(c){ return __chunk(c.ck); }));
  return __allP;
}
function __start(){
  fetch('data/library-diseases/index.json').then(function(r){ return r.json(); }).then(function(idx){
    __idx = idx;
    (idx.src||[]).forEach(function(s){ SRC.push(s); });
    var want = '';
    try { want = new URLSearchParams(location.search).get('crop') || ''; } catch(e) {}
    var pre = want ? [want] : (idx.crops||[]).slice(0, 4).map(function(c){ return c.ck; });
    return Promise.all(pre.map(__chunk)).then(function(){ __boot(); });
  }).catch(function(){ __boot(); });
}
__start();
function __boot(){




function __qel(){ return document.querySelector('.sbox input[type=\'search\']') || document.getElementById('q'); }
var PAGE = 60, shown = 0, list = [];
function norm(s){s=(s||'').toString();s=s.replace(/[\u064B-\u0652\u0670\u0640]/g,'');s=s.replace(/[\u0623\u0625\u0622\u0671]/g,'\u0627');s=s.replace(/\u0629/g,'\u0647');s=s.replace(/\u0649/g,'\u064A');s=s.replace(/\u0624/g,'\u0648');s=s.replace(/\u0626/g,'\u064A');s=s.replace(/\s+/g,' ').toLowerCase();return s.trim();}
__hindex();
var crops = {};
(__idx.crops||[]).forEach(function(c){ crops[c.c] = c.n; });
var sel = document.getElementById('fcrop');
Object.keys(crops).sort().forEach(function(c){
  var o = document.createElement('option'); o.value = c; o.textContent = c + ' (' + crops[c] + ')'; sel.appendChild(o);
});
var kinds = {};
(__idx.kinds||[]).forEach(function(x){ kinds[x.k] = x.n; });
var fbar = document.querySelector('.filters');
Object.keys(kinds).sort(function(a,b){return kinds[b]-kinds[a];}).forEach(function(k){
  var b = document.createElement('button'); b.type='button'; b.dataset.k = k; b.textContent = k + ' (' + kinds[k] + ')'; fbar.appendChild(b);
});
var __s_s_total = document.getElementById('s-total'); if(__s_s_total) __s_s_total.textContent = DATA.length;
var __s_s_img = document.getElementById('s-img'); if(__s_s_img) __s_s_img.textContent = DATA.filter(function(d){return !!d.img;}).length;
var __s_s_crop = document.getElementById('s-crop'); if(__s_s_crop) __s_s_crop.textContent = Object.keys(crops).length;
var __sl = document.getElementById('srclist'); if(__sl) __sl.innerHTML = SRC.map(function(s){
  return '<li><b>' + esc(s.name) + '</b> — ' + s.n + ' مرض · ' + esc(s.crops.slice(0,6).join('، ')) + (s.crops.length>6?'…':'') + '</li>';
}).join('');
function esc(s){return (s||'').replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
var kind = '', onlyImg = false;
fbar.addEventListener('click', function(e){
  var b = e.target.closest('button'); if(!b) return;
  kind = b.dataset.k || '';
  [].forEach.call(fbar.querySelectorAll('button'), function(x){ x.classList.toggle('on', x===b); });
  apply();
});
sel.addEventListener('change', apply);
var fnoimg = document.getElementById('fnoimg');
if(NODATA.length){ fnoimg.textContent = 'أمراض من غير صورة (' + NODATA.length + ')'; } else { fnoimg.style.display='none'; }
fnoimg.addEventListener('click', function(){
  mode = (mode === 'noimg') ? 'img' : 'noimg';
  fnoimg.classList.toggle('on', mode === 'noimg');
  apply();
});
// فلتر المحصول من الرابط: library-diseases.html?crop=eggplant
window.addEventListener('load', function(){
  var q = '';
  try { q = new URLSearchParams(location.search).get('crop') || ''; } catch(e) {}
  if (!q) return;
  var k2n = {}; DATA.forEach(function(d){ if (d.ck) k2n[d.ck] = d.c; });
  var want = k2n[q] || q;
  var ok = [].slice.call(sel.options).some(function(o){ return o.value === want; });
  if (ok) { sel.value = want; apply(); }
});
__qel().addEventListener('input', apply);
var mode = 'img';
function __apply0(){
  var nq = norm(__qel().value);
  var crop = sel.value;
  var SRCARR = (mode === 'noimg') ? NODATA : DATA;
  if (mode === 'noimg') {
    list = SRCARR.filter(function(d){
      if (crop && d.c !== crop) return false;
      if (kind && d.k !== kind) return false;
      if (nq && norm(d.n + ' ' + d.c + ' ' + d.k + ' ' + (d.sy || '')).indexOf(nq) === -1) return false;
      return true;
    });
    document.getElementById('count').textContent = list.length ? ('أمراض من غير صورة: ' + Math.min(PAGE, list.length) + ' من ' + list.length) : 'مفيش أمراض من غير صورة في الاختيار ده.';
    document.getElementById('grid').innerHTML = '';
    shown = 0;
    more();
    return;
  }
  list = DATA.filter(function(d){
    if (crop && d.c !== crop) return false;
    if (kind && d.k !== kind) return false;
    if (onlyImg && !d.img) return false;
    if (nq && d._h.indexOf(nq) === -1) return false;
    return true;
  });
  document.getElementById('count').textContent = 'المعروض: ' + Math.min(PAGE, list.length) + ' من ' + list.length + ' نتيجة' + (__allP ? '' : ' · المكتبة ' + ((__idx && __idx.total) || 0) + ' بطاقة');
  document.getElementById('grid').innerHTML = '';
  shown = 0;
  more();
}
function card(d){
  var url = 'crop.html?c=' + encodeURIComponent(d.ck) + '&d=' + encodeURIComponent(d.id);
  var img = d.img ? '<img loading="lazy" decoding="async" src="' + d.img + '"'
      + (d.ss ? ' srcset="' + d.ss + '" sizes="(max-width:699px) 92vw, 430px"' : '')
      + (d.w ? ' width="' + d.w + '" height="' + d.h + '" style="max-width:' + d.w + 'px"' : '')
      + ' alt="' + esc(d.n) + '">' : '<div class="noimg">من غير صورة</div>';
  var b = (d.b && d.b.length) ? '<ul class="b">' + d.b.map(function(x){return '<li>'+esc(x)+'</li>';}).join('') + '</ul>' : '';
  var t = d.t ? '<p class="treat">العلاج: ' + esc(d.t) + '</p>' : '';
  var ra = (d.ra && d.ra.length) ? '<p class="ra"><b>مواد فعالة مسجلة على المحصول:</b> ' + esc(d.ra.slice(0,6).join('، ')) + '</p>' : '';
  var an = (d.ra && d.ra.length) ? (d.an ? '<p class="note">' + esc(d.an) + '</p>' : '')
         : '<p class="note">مفيش مواد فعالة مسجلة على المحصول من نفس نوع الآفة ده في بيانات الموقع.</p>';
  var ef = '';
  if (d.ef) {
    var rows = (d.ef.a || []).map(function(a){
      var nm = a.ar ? (a.ar + (a.a ? ' (' + a.a + ')' : '')) : (a.a || '');
      var line = nm ? (nm + (a.d ? ' — ' + a.d : '')) : (a.d || '');
      return line ? '<span style="display:block;padding:1px 0">• ' + esc(line) + '</span>' : '';
    }).join('');
    var more = (d.ef.n_act > (d.ef.a || []).length) ? '<span style="display:block;opacity:.75">+' + (d.ef.n_act - d.ef.a.length) + ' مادة كمان</span>' : '';
    var body = rows || (d.ef.x ? '<span style="display:block">' + esc(d.ef.x) + '</span>' : '');
    ef = '<div class="ra"><b style="display:block;margin-bottom:3px">' + esc(d.ef.t) + '</b>' + body + more
       + (d.ef.n ? '<i style="display:block;font-size:10.5px;opacity:.8;margin-top:3px">' + esc(d.ef.n) + '</i>' : '') + '</div>';
  }
  var pn = d.pn ? '<p class="note">' + esc(d.pn) + '</p>' : '';
  var s = d.s ? '<p class="src">' + esc(d.s) + '</p>' : '';
  return '<a class="card" href="' + url + '">' + img + '<div class="cbody">'
       + (d.k ? '<span class="kind">' + esc(d.k) + '</span>' : '')
       + '<h2>' + esc(d.n) + '</h2><p class="crop">' + esc(d.c) + (d.sc ? ' · ' + esc(d.sc) : '') + '</p>'
       + b + t + (ef || (ra + an)) + pn + s + '</div></a>';
}
function cardNoImg(d){
  var url = 'crop.html?c=' + encodeURIComponent(d.ck) + '&d=' + encodeURIComponent(d.id);
  var why = d.why === 'noimg' ? 'مفيش صورة في الداتا' : (d.why === 'lowres' ? 'الصورة أقل من ٧٠٠ بكسل' : 'الصورة على محصول تاني — تحت المراجعة');
  var ac = (d.ac || []).map(function(a){
    var nm = a.ar ? (a.ar + (a.a ? ' (' + a.a + ')' : '')) : (a.a || '');
    var line = nm ? (nm + (a.d ? ' — ' + a.d : '')) : (a.d || '');
    return line ? '<span style="display:block;padding:1px 0">• ' + esc(line) + '</span>' : '';
  }).join('');
  var pd = (d.pd || []).map(function(x){
    var bits = [];
    if (x.t) bits.push(x.t);
    if (x.a) bits.push(x.a);
    if (x.r) bits.push(x.r);
    if (x.p !== null && x.p !== undefined && x.p !== '' && x.p !== 0 && x.p !== '0') bits.push('فترة أمان ' + x.p + ' أيام');
    return bits.length ? '<span style="display:block;padding:1px 0">• ' + esc(bits.join(' — ')) + '</span>' : '';
  }).join('');
  var pnh = pd ? '<div class="ra"><b style="display:block;margin-bottom:3px">مستحضرات مسجّلة</b>' + pd + '</div>' : '';
  var pr = (d.pr || []).filter(Boolean);
  var prh = pr.length ? '<p class="note"><b>مستحضرات:</b> ' + esc(pr.join('، ')) + '</p>' : '';
  return '<div class="card noimgc"><div class="cbody">'
    + '<span class="badge">من غير صورة — ' + esc(why) + '</span>'
    + (d.k ? '<span class="kind">' + esc(d.k) + '</span>' : '')
    + '<h2>' + esc(d.n) + '</h2><p class="crop">' + esc(d.c) + (d.sc ? ' · ' + esc(d.sc) : '') + '</p>'
    + (d.sy ? '<p class="treat"><b>الأعراض:</b> ' + esc(d.sy) + '</p>' : '')
    + ((d.df || []).length ? '<p class="note"><b>متلخبطهوش مع:</b> ' + esc(d.df.join('، ')) + '</p>' : '')
    + (d.t ? '<p class="treat"><b>العلاج الزراعي والحيوي:</b> ' + esc(d.t) + '</p>' : '')
    + (d.tx ? '<p class="note">' + esc(d.tx) + '</p>' : '')
    + (ac ? '<div class="ra"><b style="display:block;margin-bottom:3px">مواد فعالة بمعدلاتها</b>' + ac + '</div>' : '')
    + pnh + prh
    + '<p class="src"><a href="' + url + '">افتح صفحة المدخل</a></p>'
    + '</div></div>';
}
function more(){
  if (!__allP && shown >= list.length) { __loadNext().then(function(){ __hindex(); __apply0(); }); return; }
  var grid = document.getElementById('grid');
  var next = list.slice(shown, shown + PAGE);
  grid.insertAdjacentHTML('beforeend', next.map(mode === 'noimg' ? cardNoImg : card).join(''));
  shown += next.length;
  var btn = document.getElementById('more');
  btn.hidden = shown >= list.length && !!__allP;
  btn.textContent = __allP ? ('حمّل أكتر (' + Math.max(0, list.length - shown) + ' باقي)') : ('حمّل أكتر من المكتبة (' + ((__idx && __idx.total) || 0) + ' بطاقة)');
  document.getElementById('count').textContent = 'المعروض: ' + shown + ' من ' + list.length + ' نتيجة' + (__allP ? '' : ' · المكتبة ' + ((__idx && __idx.total) || 0) + ' بطاقة');
  if (!list.length) grid.innerHTML = '<div class="empty">مفيش نتيجة للفلتر ده. جرّب محصول تاني أو نوع تاني.</div>';
}
document.getElementById('more').addEventListener('click', more);
window.addEventListener('scroll', function(){
  if (shown >= list.length && __allP) return;
  if (window.innerHeight + window.scrollY > document.body.offsetHeight - 900) more();
});


function apply(){
  if (!__allP) { __loadAll().then(function(){ __hindex(); __apply0(); }); return; }
  __apply0();
}

__apply0();
}
