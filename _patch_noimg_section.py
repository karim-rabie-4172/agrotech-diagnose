import io

p = '_build_library_diseases.py'
s = io.open(p, encoding='utf-8').read()

# ---------- 1) build the no-image rows ----------
anchor = "src_rows = sorted(({'name': k, 'n': v['n'], 'crops': sorted(v['crops'])} for k, v in sources.items()),"
assert s.count(anchor) == 1
NOROWS = '''
# ------- المداخل اللي ملهاش صورة (أو صورتها أقل من 700) لقسم منفصل -------
norows = []
for key, crop in CONTENT.items():
    if not isinstance(crop, dict):
        continue
    crop_name = crop.get('name_ar') or NAMES.get(key, key)
    for e in (crop.get('entries') or []):
        if not isinstance(e, dict) or not (e.get('name_ar') or '').strip():
            continue
        _img = ''
        for _c in (e.get('img'), e.get('img2'), e.get('img3')):
            _q = (_c or '').split('?')[0]
            if ok_img(_q):
                _img = _q
                break
        if not _img:
            for _g in (e.get('imgs') or []):
                _q = ((_g.get('src') if isinstance(_g, dict) else _g) or '').split('?')[0]
                if ok_img(_q):
                    _img = _q
                    break
        _key = '%s|%s' % (key, (e.get('id') or '').strip())
        if _img and _key not in HIDDEN_XC:
            continue  # معروض في المكتبة الأساسية
        _has_any = any((c or '').split('?')[0] and os.path.exists((c or '').split('?')[0])
                       for c in (e.get('img'), e.get('img2'), e.get('img3')))
        _why = 'crosscrop' if _key in HIDDEN_XC else ('lowres' if _has_any else 'noimg')
        _ctl = e.get('control') if isinstance(e.get('control'), dict) else {}
        _tb = [str(_ctl.get(k) or '').strip() for k in ('cultural', 'biological')]
        _tx = e.get('control_extra')
        _txs = ' '.join(str(x) for x in _tx) if isinstance(_tx, list) else str(_tx or '')
        _ef = efficacy_of(e)
        norows.append({
            'n': e['name_ar'].strip(),
            'c': crop_name,
            'ck': key,
            'id': (e.get('id') or '').strip(),
            'k': (e.get('kind') or '').strip(),
            'sc': (e.get('scientific') or '').strip(),
            'sy': re.sub(r'\\s+', ' ', str(e.get('symptoms') or '')).strip()[:700],
            'df': [str(x.get('label') or x.get('id') or '').strip() for x in (e.get('differ') or []) if isinstance(x, dict)],
            't': re.sub(r'\\s+', ' ', ' '.join([x for x in _tb if x])).strip()[:420],
            'tx': re.sub(r'\\s+', ' ', _txs).strip()[:320],
            'ac': ([{'ar': a['ar'], 'a': a['a'], 'd': active_rate(a)} for a in _ef['actives'][:12]] if _ef else []),
            'pr': [str(x.get('trade') or x.get('name') or x.get('title') or '').strip()
                   for x in (e.get('products') or []) if isinstance(x, dict)][:8],
            'why': _why,
        })

'''
s = s.replace(anchor, NOROWS + anchor, 1)

# ---------- 2) json + placeholder ----------
o = "data_json = json.dumps(rows, ensure_ascii=False, separators=(',', ':'))"
assert s.count(o) == 1
s = s.replace(o, o + "\nno_json = json.dumps(norows, ensure_ascii=False, separators=(',', ':'))", 1)

o = "var DATA = __DATA__;"
assert s.count(o) == 1
s = s.replace(o, o + "\nvar NODATA = __NODATA__;", 1)

o = "page = PAGE.replace('__DATA__', data_json).replace('__SRC__', src_json)"
assert s.count(o) == 1
s = s.replace(o, "page = PAGE.replace('__DATA__', data_json).replace('__SRC__', src_json).replace('__NODATA__', no_json)", 1)

# ---------- 3) toggle button ----------
o = """    <button type="button" data-k="">كل الأنواع</button>"""
assert s.count(o) == 1
s = s.replace(o, """    <button type="button" data-k="">كل الأنواع</button>
    <button type="button" id="fnoimg" class="noimgbtn">أمراض من غير صورة (0)</button>""", 1)

# ---------- 4) css for the new card ----------
o = ".noimg{height:74px;"
assert s.count(o) == 1
s = s.replace(o, """.noimgbtn.on{background:#8a4b1e;color:#fff;border-color:#8a4b1e}
.card.noimgc{border-style:dashed}
.badge{display:inline-block;font-size:11px;font-weight:900;background:#fbe9d6;color:#8a4b1e;border-radius:999px;padding:3px 9px;margin-bottom:6px}
.noimg{height:74px;""", 1)

# ---------- 5) JS: mode + card ----------
o = "function apply(){"
assert s.count(o) == 1
s = s.replace(o, """var mode = 'img';
function apply(){""", 1)

o = """  var nq = norm(document.getElementById('q').value);
  var crop = sel.value;
  list = DATA.filter(function(d){"""
assert s.count(o) == 1
s = s.replace(o, """  var nq = norm(document.getElementById('q').value);
  var crop = sel.value;
  var SRCARR = (mode === 'noimg') ? NODATA : DATA;
  if (mode === 'noimg') {
    list = SRCARR.filter(function(d){
      if (crop && d.c !== crop) return false;
      if (kind && d.k !== kind) return false;
      if (nq && norm(d.n + ' ' + d.c + ' ' + d.k + ' ' + (d.sy || '')).indexOf(nq) === -1) return false;
      return true;
    });
    document.getElementById('count').textContent = 'أمراض من غير صورة: ' + Math.min(PAGE, list.length) + ' من ' + list.length;
    document.getElementById('grid').innerHTML = '';
    shown = 0;
    more();
    return;
  }
  list = DATA.filter(function(d){""", 1)

o = """  var next = list.slice(shown, shown + PAGE);
  grid.insertAdjacentHTML('beforeend', next.map(card).join(''));"""
assert s.count(o) == 1
s = s.replace(o, """  var next = list.slice(shown, shown + PAGE);
  grid.insertAdjacentHTML('beforeend', next.map(mode === 'noimg' ? cardNoImg : card).join(''));""", 1)

o = """function more(){"""
assert s.count(o) == 1
CARDNOIMG = '''function cardNoImg(d){
  var url = 'crop.html?c=' + encodeURIComponent(d.ck) + '&d=' + encodeURIComponent(d.id);
  var why = d.why === 'noimg' ? 'مفيش صورة في الداتا' : (d.why === 'lowres' ? 'الصورة أقل من ٧٠٠ بكسل' : 'الصورة على محصول تاني — تحت المراجعة');
  var ac = (d.ac || []).map(function(a){
    var nm = a.ar ? (a.ar + (a.a ? ' (' + a.a + ')' : '')) : (a.a || '');
    var line = nm ? (nm + (a.d ? ' — ' + a.d : '')) : (a.d || '');
    return line ? '<span style="display:block;padding:1px 0">• ' + esc(line) + '</span>' : '';
  }).join('');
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
    + prh
    + '<p class="src"><a href="' + url + '">افتح صفحة المدخل</a></p>'
    + '</div></div>';
}
function more(){'''
s = s.replace(o, CARDNOIMG, 1)

# ---------- 6) button wiring ----------
o = "sel.addEventListener('change', apply);"
assert s.count(o) == 1
s = s.replace(o, """sel.addEventListener('change', apply);
var fnoimg = document.getElementById('fnoimg');
fnoimg.textContent = 'أمراض من غير صورة (' + NODATA.length + ')';
fnoimg.addEventListener('click', function(){
  mode = (mode === 'noimg') ? 'img' : 'noimg';
  fnoimg.classList.toggle('on', mode === 'noimg');
  apply();
});""", 1)

io.open(p, 'w', encoding='utf-8').write(s)
print('library: no-image section added')
