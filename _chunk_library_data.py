#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يقسّم بيانات مكتبة الأمراض لكل محصول. Idempotent."""
import io
import json
import os
import re
import sys

SRC = 'data/library-diseases.js'
DIR = 'data/library-diseases'
MARK = '/* chunked-v1 */'

LOADER = """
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
"""

WRAP = """
function apply(){
  if (!__allP) { __loadAll().then(function(){ __hindex(); __apply0(); }); return; }
  __apply0();
}
"""


def grab(text, name):
    i = text.find('var %s = ' % name)
    if i < 0:
        return (None, None)
    j = text.find('];', i)
    if j < 0:
        return (None, None)
    raw = text[i + len('var %s = ' % name): j + 1]
    try:
        return (json.loads(raw), text[i: j + 2])
    except Exception:
        return (None, None)


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else '.'
    os.chdir(root)
    if not os.path.exists(SRC):
        print('no', SRC); return
    text = io.open(SRC, encoding='utf-8').read()
    if MARK in text:
        print('already chunked'); return
    data, data_txt = grab(text, 'DATA')
    nodata, nodata_txt = grab(text, 'NODATA')
    src, src_txt = grab(text, 'SRC')
    if data is None or nodata is None or src is None:
        print('parse failed'); return

    os.makedirs(DIR, exist_ok=True)
    by_crop, by_crop_n = {}, {}
    for d in data:
        by_crop.setdefault(d.get('ck') or 'x', []).append(d)
    for d in nodata:
        by_crop_n.setdefault(d.get('ck') or 'x', []).append(d)
    crops, kinds = [], {}
    for ck, items in by_crop.items():
        crops.append({'ck': ck, 'c': items[0].get('c', ''), 'n': len(items)})
        for it in items:
            if it.get('k'):
                kinds[it['k']] = kinds.get(it['k'], 0) + 1
    for ck, items in by_crop.items():
        json.dump({'d': items, 'n': by_crop_n.get(ck, [])},
                  io.open(os.path.join(DIR, ck + '.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    for ck, items in by_crop_n.items():
        if ck not in by_crop:
            json.dump({'d': [], 'n': items},
                      io.open(os.path.join(DIR, ck + '.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    json.dump({'total': len(data), 'nodata': len(nodata),
               'crops': sorted(crops, key=lambda x: x['c']),
               'kinds': [{'k': k, 'n': n} for k, n in sorted(kinds.items(), key=lambda x: -x[1])],
               'src': src},
              io.open(os.path.join(DIR, 'index.json'), 'w', encoding='utf-8'), ensure_ascii=False)

    app = text.replace(data_txt, '').replace(nodata_txt, '').replace(src_txt, '')
    app = app.replace("""var crops = {};
DATA.forEach(function(d){ crops[d.c] = (crops[d.c]||0)+1; });""",
                      """var crops = {};
(__idx.crops||[]).forEach(function(c){ crops[c.c] = c.n; });""")
    app = app.replace("""var kinds = {};
DATA.forEach(function(d){ if(d.k) kinds[d.k] = (kinds[d.k]||0)+1; });""",
                      """var kinds = {};
(__idx.kinds||[]).forEach(function(x){ kinds[x.k] = x.n; });""")
    app = app.replace("DATA.forEach(function(d){ d._h = norm(d.n+' '+d.c+' '+d.k+' '+d.sc+' '+(d.b||[]).join(' ')+' '+d.t); });",
                      "__hindex();")
    app = re.sub(r"document\.getElementById\('(s-total|s-img|s-crop)'\)\.textContent = ([^;]+);",
                 lambda m: "var __s_%s = document.getElementById('%s'); if(__s_%s) __s_%s.textContent = %s;" % (m.group(1).replace('-','_'), m.group(1), m.group(1).replace('-','_'), m.group(1).replace('-','_'), m.group(2)), app)
    app = app.replace("document.getElementById('srclist').innerHTML = SRC.map(",
                      "var __sl = document.getElementById('srclist'); if(__sl) __sl.innerHTML = SRC.map(")
    app = app.replace("function more(){\n  var grid", "function more(){\n  if (!__allP && shown >= list.length) { __loadNext().then(function(){ __hindex(); __apply0(); }); return; }\n  var grid", 1)
    app = app.replace("btn.hidden = shown >= list.length;", "btn.hidden = shown >= list.length && !!__allP;", 1)
    app = app.replace("document.getElementById('count').textContent = 'المعروض: ' + shown + ' من ' + list.length + ' نتيجة';",
                      "document.getElementById('count').textContent = 'المعروض: ' + shown + ' من ' + list.length + ' نتيجة' + (__allP ? '' : ' · المكتبة ' + ((__idx && __idx.total) || 0) + ' بطاقة');", 1)
    app = app.replace("btn.textContent = 'حمّل أكتر (' + Math.max(0, list.length - shown) + ' باقي)';",
                      "btn.textContent = __allP ? ('حمّل أكتر (' + Math.max(0, list.length - shown) + ' باقي)') : ('حمّل أكتر من المكتبة (' + ((__idx && __idx.total) || 0) + ' بطاقة)');", 1)
    app = app.replace("document.getElementById('count').textContent = 'المعروض: ' + Math.min(PAGE, list.length) + ' من ' + list.length + ' نتيجة';",
                      "document.getElementById('count').textContent = 'المعروض: ' + Math.min(PAGE, list.length) + ' من ' + list.length + ' نتيجة' + (__allP ? '' : ' · المكتبة ' + ((__idx && __idx.total) || 0) + ' بطاقة');", 1)
    app = app.replace("  if (shown >= list.length) return;\n  if (window.innerHeight", "  if (shown >= list.length && __allP) return;\n  if (window.innerHeight", 1)
    app = app.replace("document.getElementById('q')", "__qel()")
    app = app.replace("var PAGE = 60", "function __qel(){ return document.querySelector('.sbox input[type=\\'search\\']') || document.getElementById('q'); }\nvar PAGE = 60", 1)
    app = re.sub(r'\napply\(\);\s*$', '\n', app)
    app = app.replace('function apply(){', 'function __apply0(){')
    body = 'function __boot(){\n' + app + '\n' + WRAP + '\n__apply0();\n}\n'
    mnorm = re.search(r'function norm\(s\)\{[^\n]*\}', app)
    loader = LOADER
    if mnorm:
        loader = loader.replace('var __idx = null',
                                mnorm.group(0).replace('function norm(', 'function __norm(', 1) + '\nvar __idx = null', 1)
    globals()['LOADER'] = loader
    head = MARK + '\nvar DATA = [], NODATA = [], SRC = [];\n'
    io.open(SRC, 'w', encoding='utf-8').write(head + LOADER + body)
    print('chunks: %d crops | %d cards | %d no-image' % (len(crops), len(data), len(nodata)))


if __name__ == '__main__':
    main()
