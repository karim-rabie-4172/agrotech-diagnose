#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Builds library-diseases.html: one big disease library from crop-content.json."""
import json, io, os, re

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

try:
    VAR = json.load(io.open('data/img-variants.json', encoding='utf-8'))
except Exception:
    VAR = {}


def srcset_for(p):
    v = VAR.get(p) or {}
    w = img_w(p)
    parts = []
    for t in sorted(v, key=lambda x: int(x)):
        parts.append('%s %sw' % (v[t], t))
    if w:
        parts.append('%s %dw' % (p, w))
    return ', '.join(parts) if len(parts) > 1 else ''


EFF_TITLE = 'مواد فعالة بتكافح المرض ده'



def _grp_txt(g):
    """المجموعة ممكن تكون نص أو dict {committee, code, name}."""
    if isinstance(g, dict):
        c = str(g.get('committee') or '').strip()
        code = str(g.get('code') or '').strip()
        return (c + ' ' + code).strip() if (c or code) else str(g.get('name') or '').strip()
    return str(g).strip()


def _reg_list(v):
    if isinstance(v, (list, tuple)):
        return [str(x).strip() for x in v if str(x).strip()]
    return [x.strip() for x in str(v or '').split('،') if x.strip()]


OLD_NOTE_MARK = 'المعدل وفترة الأمان بيتحددوا'


def active_rate(a):
    """معدل المادة: من dose لو موجود، وإلا من المادة نفسها (rate/unit)."""
    if not isinstance(a, dict):
        return ''
    d = a.get('dose') if isinstance(a.get('dose'), dict) else {}
    rate = str(d.get('rate') or '').strip()
    unit = str(d.get('unit') or '').strip()
    if not rate:
        rate = str(a.get('rate') or '').strip()
        unit = str(a.get('unit') or '').strip()
    if not rate:
        return ''
    if unit and unit not in rate:
        rate = (rate + ' ' + unit).strip()
    return rate


def efficacy_of(e):
    """يقرأ efficacy الجديد، ولو مش موجود يرجع للمفاتيح القديمة actives_effective."""
    ef = e.get('efficacy')
    if isinstance(ef, dict):
        acts = []
        for x in (ef.get('actives') or []):
            if not isinstance(x, dict):
                continue
            acts.append({'a': str(x.get('active') or '').strip(),
                         'ar': str(x.get('active_ar') or '').strip(),
                         'g': [_grp_txt(g) for g in (x.get('group') or []) if _grp_txt(g)],
                         'c': [str(c).strip() for c in (x.get('crops_registered') or []) if str(c).strip()],
                         'dose': x.get('dose'),
                         'rate': x.get('rate'), 'unit': x.get('unit')})
        return {'title': str(ef.get('title') or EFF_TITLE).strip(), 'actives': acts,
                'text': str(ef.get('text') or '').strip(), 'note': str(ef.get('note') or '').strip(),
                'legacy': False}
    le = e.get('actives_effective')
    if isinstance(le, list):
        acts = []
        for x in le:
            if not isinstance(x, dict):
                continue
            acts.append({'a': str(x.get('active') or '').strip(), 'ar': '',
                         'g': [], 'c': [str(c).strip() for c in (x.get('registered_on') or []) if str(c).strip()]})
        return {'title': EFF_TITLE, 'actives': acts, 'text': '',
                'note': str(e.get('actives_effective_note') or '').strip(), 'legacy': True}
    return None


def eff_html(e, acts_fallback=None, compact=False):
    ef = efficacy_of(e)
    if ef:
        head = '<b style="display:block;font-size:11.5px;margin-bottom:3px">%s</b>' % esc(ef['title'])
        rows = []
        for a in ef['actives'][:3 if compact else 12]:
            bits = []
            if a['ar']:
                bits.append(a['ar'] + ((' (%s)' % a['a']) if a['a'] else ''))
            elif a['a']:
                bits.append(a['a'])
            if a['g']:
                bits.append(' · '.join(a['g']))
            if a['c']:
                bits.append('مسجّلة على: ' + '، '.join(a['c'][:6]))
            if bits:
                rows.append('<span style="display:block;padding:2px 0">• %s</span>' % esc(' — '.join(bits)))
        more = ''
        if compact and len(ef['actives']) > 3:
            more = '<span style="display:block;opacity:.75">+%d مادة كمان</span>' % (len(ef['actives']) - 3)
        body = ''.join(rows)
        if not ef['actives'] and ef['text']:
            body = '<span style="display:block">%s</span>' % esc(ef['text'][:400])
        note = ('<i style="display:block;font-size:10.5px;opacity:.8;margin-top:3px">%s</i>' % esc(ef['note'])) if ef['note'] else ''
        return '<span class="t-act">%s%s%s%s</span>' % (head, body, more, note)
    if acts_fallback:
        return '<span class="t-act">المادة الفعالة: %s</span>' % esc('، '.join(acts_fallback[:3]))
    ra = [str(x).strip() for x in (e.get('registered_actives_on_crop_kind') or []) if str(x).strip()]
    if ra:
        return '<span class="t-act">مواد فعالة مسجلة على المحصول: %s</span>' % esc('، '.join(ra[:4]))
    return ''


def img_h(p):
    v = IMGW.get((p or '').split('?')[0])
    return v[1] if v else 0

AKM = json.load(io.open('data/active-kind-map.json', encoding='utf-8'))
def _ak(x):
    return AKM.get(re.sub(r'[^a-z0-9]', '', str(x).lower()), '')
def want_kind(kind):
    k = (kind or '').strip()
    if k == 'مرض فطري':
        return 'frac'
    if k in ('حشرة', 'أكاروس', 'نيماتودا'):
        return 'irac'
    if k in ('حشيشة', 'حشائش'):
        return 'hrac'
    return ''
def filter_actives(kind, actives):
    w = want_kind(kind)
    if not w:
        return []
    return [x for x in actives if _ak(x) == w]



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


def bullets(text, limit=4, cut=70):
    parts = re.split(r'[\n•]+|(?<=[.؟!])\s+', text or '')
    out = []
    for p in parts:
        p = re.sub(r'\s+', ' ', p).strip(' .،')
        if len(p) < 4:
            continue
        if len(p) > cut:
            p = p[:cut].rstrip() + '…'
        if p not in out:
            out.append(p)
        if len(out) >= limit:
            break
    return out


rows = []
sources = {}
for key, crop in CONTENT.items():
    if not isinstance(crop, dict):
        continue
    crop_name = crop.get('name_ar') or NAMES.get(key, key)
    for e in (crop.get('entries') or []):
        if not isinstance(e, dict) or not (e.get('name_ar') or '').strip():
            continue
        img = ''
        for _cand in (e.get('img'), e.get('img2'), e.get('img3')):
            _c = (_cand or '').split('?')[0]
            if ok_img(_c):
                img = _c
                break
        if not img:
            for g in (e.get('imgs') or []):
                _c = ((g.get('src') if isinstance(g, dict) else g) or '').split('?')[0]
                if ok_img(_c):
                    img = _c
                    break
        src_name = (e.get('img_source') or '').strip()
        src_page = e.get('img_page')
        src = (src_name + ((' — ص ' + str(src_page)) if src_page else '')) if src_name else ''
        if not src:
            ss = (e.get('symptoms_source') or '').strip()
            if ss:
                src = ss[:110]
        if not ok_img(img):
            continue
        if ('%s|%s' % (key, (e.get('id') or '').strip())) in HIDDEN_XC:
            continue
        if not (flat(e.get('control')).strip() or flat(e.get('control_extra')).strip()):
            continue
        rows.append({
            'n': e['name_ar'].strip(),
            'c': crop_name,
            'ck': key,
            'id': (e.get('id') or '').strip(),
            'k': (e.get('kind') or '').strip(),
            'sc': (e.get('scientific') or '').strip(),
            'img': img,
            'b': bullets(e.get('symptoms')),
            't': (re.sub(r'\s+', ' ', flat(e.get('control'))).strip() or re.sub(r'\s+', ' ', flat(e.get('control_extra'))).strip())[:170],
            'ra': [str(x).strip() for x in (e.get('registered_actives_on_crop_kind') or []) if str(x).strip()],
            'an': re.sub(r'\s+', ' ', str(e.get('actives_note') or '')).strip()[:220],
            'pn': re.sub(r'\s+', ' ', str(e.get('products_note') or '')).strip()[:220],
            's': src,
            'w': img_w(img),
            'h': img_h(img),
            'ss': srcset_for(img),
            'ef': (lambda _x: ({'t': _x['title'], 'a': [{'ar': a['ar'], 'a': a['a'], 'd': active_rate(a)} for a in _x['actives']], 'x': _x['text'][:300], 'n': ('' if OLD_NOTE_MARK in _x['note'] else _x['note']), 'n_act': len(_x['actives']), 'lg': _x['legacy']} if _x else None))(efficacy_of(e)),
        })
        if src_name:
            d = sources.setdefault(src_name, {'n': 0, 'crops': set()})
            d['n'] += 1
            d['crops'].add(crop_name)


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
            'sy': re.sub(r'\s+', ' ', str(e.get('symptoms') or '')).strip()[:700],
            'df': [str(x.get('label') or x.get('id') or '').strip() for x in (e.get('differ') or []) if isinstance(x, dict)],
            't': re.sub(r'\s+', ' ', ' '.join([x for x in _tb if x])).strip()[:420],
            'tx': re.sub(r'\s+', ' ', _txs).strip()[:320],
            'ac': ([{'ar': a['ar'], 'a': a['a'], 'd': active_rate(a)} for a in _ef['actives'][:12]] if _ef else []),
            'pr': [str(x.get('trade') or x.get('name') or x.get('title') or '').strip()
                   for x in (e.get('products') or []) if isinstance(x, dict)][:8],
            'why': _why,
            'pd': [{'t': str(x.get('product') or '').strip(),
                    'a': str(x.get('active_ar') or x.get('active') or '').strip(),
                    'r': (str(x.get('rate') or '').strip() + ((' ' + str(x.get('unit')).strip()) if x.get('unit') and str(x.get('unit')).strip() not in str(x.get('rate') or '') else '')).strip(),
                    'p': x.get('phi')}
                   for x in (e.get('product_names') or []) if isinstance(x, dict)][:12],
        })

src_rows = sorted(({'name': k, 'n': v['n'], 'crops': sorted(v['crops'])} for k, v in sources.items()),
                  key=lambda r: -r['n'])

data_json = json.dumps(rows, ensure_ascii=False, separators=(',', ':'))
no_json = json.dumps(norows, ensure_ascii=False, separators=(',', ':'))
src_json = json.dumps(src_rows, ensure_ascii=False, separators=(',', ':'))

PAGE = '''<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>مكتبة الأمراض — اجرو تيك جروب</title>
<meta name="description" content="مكتبة واحدة لكل أمراض وآفات المحاصيل: صورة المرض، الأعراض، العلاج، والمصدر ورقم الصفحة.">
<link rel="manifest" href="/agrotech-diagnose/manifest.json?v=570">
<link rel="icon" href="/agrotech-diagnose/favicon-2026.ico?v=570" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="/agrotech-diagnose/icons/agrotech-32-2026.png?v=570">
<link rel="icon" type="image/svg+xml" href="/agrotech-diagnose/icons/agrotech-icon-2026.svg?v=570">
<link rel="apple-touch-icon" sizes="180x180" href="/agrotech-diagnose/icons/agrotech-180-2026.png?v=570">
<link href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;700;900&display=swap" rel="stylesheet">
<style>
*{box-sizing:border-box}
html,body{max-width:100%;overflow-x:hidden}
body{margin:0;background:#f7f4ec;color:#0b2e22;font-family:Cairo,system-ui,-apple-system,"Segoe UI",sans-serif;line-height:1.65}
a{color:inherit}
.w{max-width:900px;margin:0 auto;padding:0 14px}
header{background:#0b2e22;color:#f4e4b6;padding:14px 0 16px}
.brand{display:flex;align-items:center;gap:8px;font-weight:900;font-size:15px}
.brand i{width:26px;height:26px;border-radius:8px;background:#c8a24a;display:inline-block}
h1{font-size:21px;margin:12px 0 4px}
.sub{margin:0;font-size:13px;opacity:.85}
.stats{display:flex;gap:8px;margin-top:12px;flex-wrap:wrap}
.stat{background:rgba(255,255,255,.1);border:1px solid rgba(244,228,182,.35);border-radius:12px;padding:8px 12px;font-size:12.5px;font-weight:800}
.stat b{font-size:16px;color:#fff}
.bar{position:sticky;top:0;z-index:5;background:#f7f4ec;border-bottom:1px solid #e3ddcc;padding:10px 0}
.sbox{display:flex;gap:8px}
.sbox input{flex:1;min-width:0;border:1.5px solid #dcd7c6;border-radius:12px;padding:11px 14px;font:inherit;font-size:15px;background:#fff;color:#0b2e22}
.sbox input:focus{outline:3px solid #c8a24a}
.filters{display:flex;gap:8px;overflow-x:auto;padding:10px 0 2px;-webkit-overflow-scrolling:touch;max-width:100%}
.filters select{max-width:58vw;text-overflow:ellipsis}
.filters select,.filters button{border:1.5px solid #dcd7c6;background:#fff;color:#0b2e22;border-radius:999px;padding:8px 14px;font:inherit;font-size:13px;font-weight:800;white-space:nowrap;cursor:pointer}
.filters button.on{background:#0b2e22;color:#f4e4b6;border-color:#0b2e22}
main{padding:12px 0 30px}
.count{font-size:13px;color:#5d6f64;font-weight:800;margin:6px 0 12px}
.grid{display:grid;grid-template-columns:minmax(0,1fr);gap:12px}
@media(min-width:700px){.grid{grid-template-columns:1fr 1fr}}
.card{background:#fff;border:1.5px solid #e3ddcc;border-radius:16px;overflow:hidden;text-decoration:none;display:flex;flex-direction:column;min-width:0}
.card img{width:auto;height:auto;max-width:100%;max-height:260px;object-fit:contain;background:#f4f1e6;display:block;margin:0 auto}
.noimgbtn.on{background:#8a4b1e;color:#fff;border-color:#8a4b1e}
.card.noimgc{border-style:dashed}
.badge{display:inline-block;font-size:11px;font-weight:900;background:#fbe9d6;color:#8a4b1e;border-radius:999px;padding:3px 9px;margin-bottom:6px}
.noimg{height:74px;background:#eef3ea;display:flex;align-items:center;justify-content:center;font-size:12px;font-weight:800;color:#7d8d83}
.cbody{padding:11px 13px 13px}
.kind{display:inline-block;font-size:11px;font-weight:900;background:#eef3ea;color:#0b2e22;border-radius:999px;padding:2px 9px;margin-bottom:5px}
.card h2{font-size:15.5px;margin:0 0 3px;font-weight:900}
.crop{font-size:12px;color:#5d6f64;font-weight:800;margin:0 0 7px}
ul.b{list-style:none;margin:0 0 8px;padding:0;display:flex;flex-wrap:wrap;gap:5px}
ul.b li{font-size:11.5px;background:#f7f4ec;border:1px solid #e6e0cf;border-radius:8px;padding:3px 8px;color:#33463b}
.treat{font-size:12.5px;color:#0b2e22;margin:0 0 8px;background:#eef3ea;border-radius:9px;padding:6px 9px}
.src{font-size:11px;color:#6b7a70;font-weight:700;margin:0}
.ra{font-size:11.5px;margin:0 0 6px;color:#0b2e22;background:#eef3ea;border-radius:9px;padding:5px 8px}
.note{font-size:11px;margin:0 0 6px;color:#5d6f64;line-height:1.5}
.more{display:block;width:100%;margin:16px 0 0;border:0;border-radius:14px;background:#0b2e22;color:#f4e4b6;font:inherit;font-weight:900;padding:14px;cursor:pointer}
.srclist{margin:26px 0 0;background:#fff;border:1.5px solid #e3ddcc;border-radius:16px;padding:14px}
.srclist h2{margin:0 0 4px;font-size:17px}
.srclist p.h{margin:0 0 10px;font-size:12.5px;color:#5d6f64}
.srclist li{font-size:12.5px;margin-bottom:7px}
.srclist li b{font-weight:900}
.empty{background:#fff;border:1.5px dashed #d9d2bd;border-radius:14px;padding:18px;text-align:center;color:#5d6f64;font-size:14px}
footer{background:#0b2e22;color:#f4e4b6;padding:18px 0;font-size:12.5px;text-align:center;margin-top:26px}
footer b{color:#fff}
</style>
</head>
<body>
<header><div class="w">
  <div class="brand"><i></i> اجرو تيك جروب</div>
  <h1>مكتبة الأمراض</h1>
  <p class="sub">كل مرض وآفة في الموقع في مكان واحد: الصورة، الأعراض، العلاج، والمصدر ورقم الصفحة.</p>
  <div class="stats">
    <div class="stat"><b id="s-total">0</b> مرض/آفة</div>
    <div class="stat"><b id="s-img">0</b> بصورة</div>
    <div class="stat"><b id="s-crop">0</b> محصول</div>
  </div>
</div></header>
<div class="bar"><div class="w">
  <div class="sbox"><input id="q" type="search" placeholder="ابحث في المكتبة: اسم مرض، عرض، محصول…" aria-label="بحث" autocomplete="off"></div>
  <div class="filters">
    <select id="fcrop" aria-label="المحصول"><option value="">كل المحاصيل</option></select>
    <button type="button" data-k="">كل الأنواع</button>
    <button type="button" id="fnoimg" class="noimgbtn">أمراض من غير صورة (0)</button>
  </div>
</div></div>
<main><div class="w">
  <p class="count" id="count"></p>
  <div class="grid" id="grid"></div>
  <button class="more" id="more" type="button" hidden>حمّل أكتر</button>
  <div class="srclist">
    <h2>المصادر</h2>
    <p class="h">كل مرجع استخدمنا منه صور في المكتبة، وعدد الأمراض اللي اتسحبت منه، والمحاصيل اللي ظهر فيها.</p>
    <ul id="srclist" style="list-style:none;padding:0;margin:0"></ul>
  </div>
</div></main>
<footer><div class="w">اجرو تيك جروب — <b>م. كريم ربيع</b></div></footer>
<script>
var DATA = __DATA__;
var NODATA = __NODATA__;
var SRC = __SRC__;
var PAGE = 60, shown = 0, list = [];
function norm(s){s=(s||'').toString();s=s.replace(/[\\u064B-\\u0652\\u0670\\u0640]/g,'');s=s.replace(/[\\u0623\\u0625\\u0622\\u0671]/g,'\\u0627');s=s.replace(/\\u0629/g,'\\u0647');s=s.replace(/\\u0649/g,'\\u064A');s=s.replace(/\\u0624/g,'\\u0648');s=s.replace(/\\u0626/g,'\\u064A');s=s.replace(/\\s+/g,' ').toLowerCase();return s.trim();}
DATA.forEach(function(d){ d._h = norm(d.n+' '+d.c+' '+d.k+' '+d.sc+' '+(d.b||[]).join(' ')+' '+d.t); });
var crops = {};
DATA.forEach(function(d){ crops[d.c] = (crops[d.c]||0)+1; });
var sel = document.getElementById('fcrop');
Object.keys(crops).sort().forEach(function(c){
  var o = document.createElement('option'); o.value = c; o.textContent = c + ' (' + crops[c] + ')'; sel.appendChild(o);
});
var kinds = {};
DATA.forEach(function(d){ if(d.k) kinds[d.k] = (kinds[d.k]||0)+1; });
var fbar = document.querySelector('.filters');
Object.keys(kinds).sort(function(a,b){return kinds[b]-kinds[a];}).forEach(function(k){
  var b = document.createElement('button'); b.type='button'; b.dataset.k = k; b.textContent = k + ' (' + kinds[k] + ')'; fbar.appendChild(b);
});
document.getElementById('s-total').textContent = DATA.length;
document.getElementById('s-img').textContent = DATA.filter(function(d){return !!d.img;}).length;
document.getElementById('s-crop').textContent = Object.keys(crops).length;
document.getElementById('srclist').innerHTML = SRC.map(function(s){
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
fnoimg.textContent = 'أمراض من غير صورة (' + NODATA.length + ')';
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
document.getElementById('q').addEventListener('input', apply);
var mode = 'img';
function apply(){
  var nq = norm(document.getElementById('q').value);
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
  list = DATA.filter(function(d){
    if (crop && d.c !== crop) return false;
    if (kind && d.k !== kind) return false;
    if (onlyImg && !d.img) return false;
    if (nq && d._h.indexOf(nq) === -1) return false;
    return true;
  });
  document.getElementById('count').textContent = 'المعروض: ' + Math.min(PAGE, list.length) + ' من ' + list.length + ' نتيجة';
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
  var grid = document.getElementById('grid');
  var next = list.slice(shown, shown + PAGE);
  grid.insertAdjacentHTML('beforeend', next.map(mode === 'noimg' ? cardNoImg : card).join(''));
  shown += next.length;
  var btn = document.getElementById('more');
  btn.hidden = shown >= list.length;
  btn.textContent = 'حمّل أكتر (' + Math.max(0, list.length - shown) + ' باقي)';
  document.getElementById('count').textContent = 'المعروض: ' + shown + ' من ' + list.length + ' نتيجة';
  if (!list.length) grid.innerHTML = '<div class="empty">مفيش نتيجة للفلتر ده. جرّب محصول تاني أو نوع تاني.</div>';
}
document.getElementById('more').addEventListener('click', more);
window.addEventListener('scroll', function(){
  if (shown >= list.length) return;
  if (window.innerHeight + window.scrollY > document.body.offsetHeight - 900) more();
});
apply();
</script>
</body>
</html>
'''

SEARCH_FORM = ('<form class="ag-srch" action="search.html" method="get" role="search" '
               'style="margin:10px 0 0;display:flex;gap:6px;width:100%">'
               '<input name="q" type="search" placeholder="ابحث: مرض، عرض، حشرة، محصول" aria-label="بحث" '
               'style="flex:1;min-width:0;border:1.5px solid #dcd7c6;border-radius:999px;padding:9px 14px;'
               'font:inherit;font-size:13.5px;background:#fff;color:#0b2e22">'
               '<button type="submit" style="border:0;border-radius:999px;background:#c8a24a;color:#0b2e22;'
               'font:inherit;font-weight:900;padding:0 14px;cursor:pointer">بحث</button></form>'
               '<a href="books.html" style="margin:8px 0 0;display:inline-block;font-size:12.5px;'
               'font-weight:800;color:#0b2e22;background:#f4e4b6;border-radius:999px;padding:6px 12px;'
               'text-decoration:none">الكتب والملفات</a>')

page = PAGE.replace('__DATA__', data_json).replace('__SRC__', src_json).replace('__NODATA__', no_json)
if 'ag-srch' not in page and page.count('</header>') == 1:
    page = page.replace('</header>', '</header>' + SEARCH_FORM, 1)
io.open('library-diseases.html', 'w', encoding='utf-8').write(page)
print('library-diseases.html: %d entries, %d sources, %d bytes' % (len(rows), len(src_rows), len(page)))
