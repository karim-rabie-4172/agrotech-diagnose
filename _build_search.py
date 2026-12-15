#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Builds search.html: one offline-capable search page over all crop entries."""
import json, io, html, re, os

CROPS = json.load(io.open('data/crops.json', encoding='utf-8'))
CONTENT = json.load(io.open('data/crop-content.json', encoding='utf-8'))
NAMES = {c['key']: c['name'] for c in CROPS if isinstance(c, dict) and 'key' in c}

# حد أدنى لعرض الصورة المعروضة (بكسل) - أقل من كده تتشال من العرض
MINW = 700

try:
    HIDDEN_XC = json.load(io.open('data/hidden-crosscrop.json', encoding='utf-8'))
except Exception:
    HIDDEN_XC = {}
try:
    IMGW = json.load(io.open('data/img-widths.json', encoding='utf-8'))
except Exception:
    IMGW = {}


_WCACHE = {}


def img_w(p):
    if not p:
        return 0
    p = p.split('?')[0]
    if p in _WCACHE:
        return _WCACHE[p]
    w = 0
    try:
        from PIL import Image
        with Image.open(p) as im:
            w = im.size[0]
    except Exception:
        v = IMGW.get(p)
        w = v[0] if v else 0
    _WCACHE[p] = w
    return w


def ok_img(p):
    return bool(p) and os.path.exists(p) and img_w(p) >= MINW


def flat(v):
    if not v:
        return ''
    if isinstance(v, str):
        return v
    if isinstance(v, list):
        return ' '.join(flat(x) for x in v)
    if isinstance(v, dict):
        return ' '.join(flat(x) for x in v.values())
    return str(v)


rows = []
for key, crop in CONTENT.items():
    if not isinstance(crop, dict):
        continue
    crop_name = crop.get('name_ar') or NAMES.get(key, key)
    for e in (crop.get('entries') or []):
        if not isinstance(e, dict) or not (e.get('name_ar') or '').strip():
            continue
        _img = ''
        for _cand in (e.get('img'), e.get('img2'), e.get('img3')):
            _c = (_cand or '').split('?')[0]
            if ok_img(_c):
                _img = _c
                break
        if not _img:
            for _g in (e.get('imgs') or []):
                _c = ((_g.get('src') if isinstance(_g, dict) else _g) or '').split('?')[0]
                if ok_img(_c):
                    _img = _c
                    break
        if not ok_img(_img):
            continue
        if ('%s|%s' % (key, (e.get('id') or '').strip())) in HIDDEN_XC:
            continue
        if not (flat(e.get('control')).strip() or flat(e.get('control_extra')).strip()):
            continue
        rows.append({
            'n': e['name_ar'].strip(),
            'sc': (e.get('scientific') or '').strip(),
            'en': (e.get('name_en') or '').strip(),
            'k': (e.get('kind') or '').strip(),
            'c': crop_name,
            'ck': key,
            'id': (e.get('id') or '').strip(),
            'sy': re.sub(r'\s+', ' ', (e.get('symptoms') or '')).strip()[:400],
            'co': re.sub(r'\s+', ' ', flat(e.get('control')))[:180],
            'im': _img,
        })

data_json = json.dumps(rows, ensure_ascii=False, separators=(',', ':'))

PAGE = '''<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>بحث — اجرو تيك جروب</title>
<meta name="description" content="ابحث في كل أمراض وآفات المحاصيل: الاسم، الأعراض، المكافحة — نتيجة فورية وانت بتكتب.">
<link rel="manifest" href="/agrotech-diagnose/manifest.json?v=570">
<link rel="icon" href="/agrotech-diagnose/favicon-2026.ico?v=570" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="/agrotech-diagnose/icons/agrotech-32-2026.png?v=570">
<link rel="icon" type="image/svg+xml" href="/agrotech-diagnose/icons/agrotech-icon-2026.svg?v=570">
<link rel="apple-touch-icon" sizes="180x180" href="/agrotech-diagnose/icons/agrotech-180-2026.png?v=570">
<link href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;700;900&display=swap" rel="stylesheet">
<style>
*{box-sizing:border-box}
body{margin:0;background:#f7f4ec;color:#0b2e22;font-family:Cairo,system-ui,-apple-system,"Segoe UI",sans-serif;line-height:1.7}
a{color:inherit}
.w{max-width:760px;margin:0 auto;padding:0 14px}
header{background:#0b2e22;color:#f4e4b6;padding:14px 0 18px}
.brand{display:flex;align-items:center;gap:8px;font-weight:900;font-size:15px}
.brand i{width:26px;height:26px;border-radius:8px;background:#c8a24a;display:inline-block}
h1{font-size:20px;margin:12px 0 4px}
.sub{margin:0;font-size:13px;opacity:.85}
.sbox{display:flex;gap:8px;margin-top:14px}
.sbox input{flex:1;min-width:0;border:0;border-radius:12px;padding:13px 14px;font:inherit;font-size:16px;background:#fff;color:#0b2e22}
.sbox input:focus{outline:3px solid #c8a24a}
.sbox button{border:0;border-radius:12px;background:#c8a24a;color:#0b2e22;font:inherit;font-weight:900;padding:0 18px;cursor:pointer}
.hint{margin:10px 0 0;font-size:12.5px;opacity:.85}
main{padding:16px 0 40px}
.count{font-size:13px;color:#5d6f64;margin:0 0 12px;font-weight:700}
.res{display:block;text-decoration:none;background:#fff;border:1.5px solid #e3ddcc;border-radius:14px;padding:12px 14px;margin-bottom:10px}
.res:active{border-color:#c8a24a}
.res h2{margin:0 0 4px;font-size:16px;font-weight:900}
.res .meta{display:flex;flex-wrap:wrap;gap:6px;font-size:11.5px;color:#5d6f64;font-weight:700;margin-bottom:6px}
.res .meta span{background:#eef3ea;border-radius:999px;padding:2px 9px}
.res p{margin:0;font-size:13px;color:#33463b}
.res p b{color:#0b2e22}
mark{background:#f6e7b8;color:#0b2e22;border-radius:4px;padding:0 2px}
.empty{background:#fff;border:1.5px dashed #d9d2bd;border-radius:14px;padding:18px;text-align:center;color:#5d6f64;font-size:14px}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin:4px 0 14px}
.chips a{text-decoration:none;font-size:13px;font-weight:800;background:#fff;border:1.5px solid #e3ddcc;border-radius:999px;padding:7px 12px}
footer{background:#0b2e22;color:#f4e4b6;padding:18px 0;font-size:12.5px;text-align:center}
footer b{color:#fff}
</style>
<style>
.res{display:flex;gap:11px;align-items:flex-start}
.rthumb{flex:0 0 68px;width:68px;height:68px;border-radius:11px;overflow:hidden;background:#EEF3E8;display:block}
.rthumb img{width:100%;height:100%;object-fit:cover;display:block}
.rbody{min-width:0;flex:1 1 auto}
@media(max-width:600px){.rthumb{flex:0 0 58px;width:58px;height:58px}}
</style></head>
<body>
<header><div class="w">
  <div class="brand"><i></i> اجرو تيك جروب</div>
  <h1>ابحث في أمراض وآفات المحاصيل</h1>
  <p class="sub">اكتب اسم المرض أو العرض أو الحشرة أو المحصول — النتيجة بتظهر وانت بتكتب.</p>
  <form class="sbox" id="sf" role="search" action="search.html" method="get">
    <input id="q" name="q" type="search" autocomplete="off" enterkeyhint="search" placeholder="مثال: بياض، اصفرار، ذبول، ذبابة بيضاء" aria-label="ابحث">
    <button type="submit">ابحث</button>
  </form>
  <p class="hint">بيبحث في الاسم والأسماء العلمية والأعراض والمكافحة — وبيتجاهل الهمزات والتشكيل.</p>
</div></header>
<main><div class="w">
  <div class="chips" id="chips"></div>
  <p class="count" id="count"></p>
  <div id="out"></div>
</div></main>
<footer><div class="w">اجرو تيك جروب — <b>م. كريم ربيع</b></div></footer>
<script>
var DATA = __DATA__;
var CHIPS = ['بياض','اصفرار','ذبول','تبقع','ذبابة بيضاء','عنكبوت أحمر','لفحة','عفن','نيماتودا','حشائش'];
function norm(s){
  s = (s||'').toString();
  s = s.replace(/[\\u064B-\\u0652\\u0670\\u0640]/g,'');
  s = s.replace(/[\\u0623\\u0625\\u0622\\u0671]/g,'\\u0627');
  s = s.replace(/\\u0629/g,'\\u0647');
  s = s.replace(/\\u0649/g,'\\u064A');
  s = s.replace(/\\u0624/g,'\\u0648');
  s = s.replace(/\\u0626/g,'\\u064A');
  s = s.replace(/\\s+/g,' ').toLowerCase();
  return s.trim();
}
for (var i=0;i<DATA.length;i++){
  var d = DATA[i];
  d._h = norm(d.n+' '+d.sc+' '+d.en+' '+d.k+' '+d.c+' '+d.sy+' '+d.co);
  d._n = norm(d.n);
  d._s = norm(d.sc);
}
var q = document.getElementById('q'), out = document.getElementById('out'),
    cnt = document.getElementById('count'), chips = document.getElementById('chips');
CHIPS.forEach(function(t){
  var a = document.createElement('a');
  a.href = '#';
  a.textContent = t;
  a.onclick = function(ev){ ev.preventDefault(); q.value = t; run(); q.focus(); };
  chips.appendChild(a);
});
function esc(s){ return (s||'').replace(/[&<>"]/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]; }); }
function hl(text, words){
  var t = esc(text);
  return t;
}
function run(){
  var raw = q.value || '';
  var nq = norm(raw);
  var words = nq ? nq.split(' ').filter(Boolean) : [];
  if (!words.length){
    out.innerHTML = '';
    cnt.textContent = 'اكتب كلمة فوق، أو اختار من الاقتراحات.';
    return;
  }
  var hits = [];
  for (var i=0;i<DATA.length;i++){
    var d = DATA[i], ok = true;
    for (var w=0; w<words.length; w++){
      if (d._h.indexOf(words[w]) === -1){ ok = false; break; }
    }
    if (!ok) continue;
    var score = 1;
    if (d._n.indexOf(nq) > -1) score = 3;
    else if (d._s.indexOf(nq) > -1) score = 2.5;
    else if (d._n.indexOf(words[0]) > -1) score = 2;
    hits.push([score, d]);
  }
  hits.sort(function(a,b){ return b[0]-a[0]; });
  var total = hits.length;
  var shown = hits.slice(0, 60);
  var html = '';
  for (var j=0;j<shown.length;j++){
    var d = shown[j][1];
    var url = 'crop.html?c=' + encodeURIComponent(d.ck) + '&d=' + encodeURIComponent(d.id);
    var sym = d.sy || d.co || '';
    if (sym.length > 130) sym = sym.slice(0,130) + '…';
    html += '<a class="res" href="' + url + '">'
       + (d.im ? '<span class="rthumb"><img src="' + d.im + '" alt="" loading="lazy" decoding="async"></span>' : '')
       + '<span class="rbody"><h2>' + esc(d.n) + '</h2>'
         +  '<div class="meta"><span>' + esc(d.c) + '</span>'
         +  (d.k ? '<span>' + esc(d.k) + '</span>' : '')
         +  (d.sc ? '<span>' + esc(d.sc) + '</span>' : '') + '</div>'
         +  '<p>' + esc(sym) + '</p></span></a>';
  }
  out.innerHTML = html || '<div class="empty">مفيش نتيجة للكلمة دي. جرّب كلمة أقصر، أو اسم المحصول، أو عرض زي «تبقع» أو «ذبول».</div>';
  cnt.textContent = total ? ('لقيت ' + total + ' نتيجة' + (total > 60 ? ' — أول ٦٠ ظاهرين' : '') + '.') : 'مفيش نتائج.';
}
var params = new URLSearchParams(location.search);
if (params.get('q')) q.value = params.get('q');
q.addEventListener('input', run);
var sfEl=document.getElementById('sf')||document.querySelector('form.hd-search');if(sfEl){sfEl.addEventListener('submit', function(ev){ ev.preventDefault(); run(); });}
run();
</script>
</body>
</html>
'''

page = PAGE.replace('__DATA__', data_json)
io.open('search.html', 'w', encoding='utf-8').write(page)
print('search.html written: %d entries, %d bytes' % (len(rows), len(page)))
