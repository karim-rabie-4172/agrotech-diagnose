#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يبني بانل «جدول الرش» التفاعلي في crop-tomato.html:
زرار مقفول → قائمة أمراض المحصول → جدول المرض المختار لوحده.
كل المستحضرات والمعدلات من data/crop-content.json (صفوف الطماطم من كتاب اللجنة ٢٠٢٦) — مفيش أي إضافة أو استنتاج.
"""
import json, re, sys

PAGE = 'crop-tomato.html'
SRC = 'data/crop-content.json'
AR = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')

def ar(n):
    return str(n).translate(AR)

def normk(s):
    return re.sub(r'\s+', '', str(s or ''))

def load():
    e = json.load(open(SRC, encoding='utf-8'))['tomato']['entries']
    try:
        V = json.load(open('data/tomato-verified.json', encoding='utf-8'))['verified']
    except Exception:
        V = {}
    try:
        AL = json.load(open('data/tomato-verified.json', encoding='utf-8')).get('aliases', {})
    except Exception:
        AL = {}
    # صفوف مش منقولة من الكتاب: بتفضل موجودة ومعلّمة، ومادتها الفعالة من مواد صفحة ٨١ المتحققة
    FLAG = {'الزراعة.البنى': {'actives': 'ميتالاكسيل-إم (Metalaxyl-M)',
                              'note': 'الصف ده مش منقول من كتاب ٢٠٢٦ — المادة الفعالة مأخوذة من مواد صفحة ٨١ المتحققة، من غير مستحضر أو معدل.'}}
    items, dropped = [], 0
    for x in e:
        rows = []
        for q in (x.get('products') or []):
            trade = (q.get('trade') or '').strip()
            v = V.get(normk(trade)) or V.get(normk(AL.get(trade, '')))
            if not trade or trade in ('—', '-', '–'):
                # قاعدة كريم: مفيش صف بيتشال — الصف بيفضل واسمه بيتعلّم لحد ما يتراجع مع المصدر
                dropped += 1
                rows.append(['اسم المستحضر غير مقروء — قيد المراجعة',
                             (q.get('active_ar') or q.get('active') or '').strip(),
                             ((q.get('form') or '') + (q.get('conc') or '')).strip(),
                             (q.get('rate') or '').strip(),
                             '' if q.get('phi') in (None, '', 0) else str(q.get('phi')), ''])
                continue
            fl = FLAG.get(trade)
            if fl:
                rows.append([trade, fl['actives'], 'قيد المراجعة', 'قيد المراجعة', '', '', fl['note']])
                continue
            if v:
                # صف متحقق من الصفحة المطبوعة: كل مواد الملصق زي ما هي مطبوعة
                rows.append([trade, v['actives'], v['form'], v['rate'], v['phi'], str(v['page'])])
            else:
                rows.append([
                    trade,
                    (q.get('active_ar') or q.get('active') or '').strip(),
                    ((q.get('form') or '') + (q.get('conc') or '')).strip(),
                    (q.get('rate') or '').strip(),
                    '' if q.get('phi') in (None, '', 0) else str(q.get('phi')), ''])

        items.append({'id': x['id'], 'name': x['name_ar'], 'kind': x.get('kind', ''), 'rows': rows})
    # اللي عنده مستحضرات الأول، وبعدها بالعدد
    items.sort(key=lambda it: (-len(it['rows']), it['name']))
    total = sum(len(it['rows']) for it in items)
    withp = sum(1 for it in items if it['rows'])
    return items, total, withp, dropped

SECTION_RE = re.compile(r'<section class="blk"><div class="blk-h"><h2>جدول الرش</h2>.*?</section>', re.S)

MARKUP = '''<section class="blk" id="spray-panel"><div class="blk-h"><h2>جدول الرش</h2><span class="cnt" id="sp-cnt">{cnt}</span></div>
  <div class="card sp-card"><div class="bar ac-blue"></div>
   <button type="button" class="sp-open" id="sp-open" aria-expanded="false" aria-controls="sp-body">
    <span class="sp-ic" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 3h6"/><path d="M10 3v5.2a6 6 0 0 0-.9 1.6L7.4 14A6 6 0 0 0 13 22h0a6 6 0 0 0 5.4-8.7l-1.8-4.1a6 6 0 0 0-1.1-1.7V3"/><path d="M7.6 15h8.8"/></svg></span>
    <span class="sp-tx"><b id="sp-open-t">آفات وإصابات المحصول</b><i id="sp-open-s">اختار المجموعة، وبعدها الإصابة، وتشوف جدول الرش بتاعها جواها (لو لها توصيات متحققة)</i></span>
    <span class="sp-go" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M14 5l-7 7 7 7"/></svg></span>
   </button>
   <p class="sp-demo" id="sp-demo" hidden>معاينة تصميم — أسماء الأمراض من قائمة المحصول نفسه، والمستحضرات والمعدلات والعدد <b>لسه تحت المراجعة مع المصدر</b> (مش أرقام نهائية).</p>
   <div class="sp-body" id="sp-body" hidden>
    <div class="sp-cats" id="sp-cats"></div>
    <div class="sp-pick" id="sp-pick" hidden>
      <div class="sp-catrow"><button type="button" class="sp-back" id="sp-catback"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M10 5l7 7-7 7"/></svg> كل المجموعات</button><b id="sp-cat-title"></b></div>
      <div class="sp-search"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.6-3.6"/></svg><input type="search" id="sp-q" placeholder="دوّر باسم المرض أو الحشرة…" autocomplete="off" aria-label="بحث في أمراض الطماطم"></div>
      <div class="sp-list" id="sp-list"></div>
      <p class="sp-none" id="sp-none" hidden>مفيش مرض بالاسم ده.</p>
    </div>
    <div class="sp-table" id="sp-table" hidden>
      <div class="sp-head"><button type="button" class="sp-back" id="sp-back"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M10 5l7 7-7 7"/></svg> رجوع للمجموعة</button><b id="sp-title"></b><span class="sp-badge" id="sp-badge"></span></div>
      <div class="sp-rows" id="sp-rows"></div>
      <p class="sp-hint" id="sp-hint" hidden></p>
      <p class="note">المعدلات من جداول توصيات لجنة المبيدات ٢٠٢٦ — راجع الملصق قبل الرش.</p>
    </div>
   </div>
  </div></section>
<script id="sp-data" type="application/json">{data}</script>
<script id="sp-js">
(function(){{
 var D=JSON.parse(document.getElementById('sp-data').textContent);
 var NOSPRAY=['نقص عنصري','اضطراب فيسيولوجي','اضطراب وراثي'];
 var CATS=[['أمراض',['مرض فطري','مرض بكتيري','فيروس','فيتوبلازما']],
           ['حشرات وأكاروس ونيماتودا',['حشرة','أكاروس','نيماتودا']],
           ['حشائش',['حشيشة']],
           ['نقص واضطرابات',['نقص عنصري','اضطراب فيسيولوجي','اضطراب وراثي']]];
 var catOf={{}}; CATS.forEach(function(c,i){{ c[1].forEach(function(k){{ catOf[k]=i; }}); }});
 D.items.forEach(function(it){{ it.cat = (it.kind in catOf) ? catOf[it.kind] : CATS.length; it.nospray = NOSPRAY.indexOf(it.kind)>-1; }});
 var curCat=null;
 var openB=document.getElementById('sp-open'),body=document.getElementById('sp-body'),
     pick=document.getElementById('sp-pick'),list=document.getElementById('sp-list'),
     tbl=document.getElementById('sp-table'),rowsB=document.getElementById('sp-rows'),
     title=document.getElementById('sp-title'),badge=document.getElementById('sp-badge'),
     back=document.getElementById('sp-back'),q=document.getElementById('sp-q'),
     none=document.getElementById('sp-none'),
     catsB=document.getElementById('sp-cats'), catTitle=document.getElementById('sp-cat-title');
 function ar(n){{return String(n).replace(/[0-9]/g,function(d){{return '٠١٢٣٤٥٦٧٨٩'[+d]}});}}
 function norm(s){{return (s||'').replace(/[\\u064B-\\u0652\\u0640]/g,'').replace(/[أإآ]/g,'ا').replace(/ى/g,'ي').replace(/ة/g,'ه').replace(/\\s+/g,' ').trim();}}
 function el(t,c,x){{var e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e;}}
 function fmt(v){{var m=(v||'').match(/^([A-Za-z.]+)([\d.]+)$/);return m?m[1]+' '+m[2]+'%':(v||'');}}
 function renderCats(){{
   catsB.innerHTML='';
   CATS.forEach(function(c,i){{
     var n=D.items.filter(function(it){{return it.cat===i;}}).length;
     var b=el('button','sp-cat'); b.type='button';
     b.appendChild(el('span','sp-cat-t',c[0]));
     b.appendChild(el('span','sp-cat-n', ar(n)+' إصابة'));
     var g=el('span','sp-cat-go'); g.innerHTML='<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M14 5l-7 7 7 7"/></svg>';
     b.appendChild(g);
     b.addEventListener('click',function(){{ openCat(i); }});
     catsB.appendChild(b);
   }});
 }}
 function openCat(i){{
   curCat=i; catTitle.textContent=CATS[i][0];
   catsB.hidden=true; pick.hidden=false; tbl.hidden=true; q.value=''; renderList();
 }}
 function renderList(){{
   var f=norm(q.value), shown=0; list.innerHTML='';
   D.items.forEach(function(it){{
     if(!f && curCat!==null && it.cat!==curCat) return;
     if(f && norm(it.name).indexOf(f)<0 && norm(it.kind).indexOf(f)<0) return;
     shown++;
     var b=el('button','sp-item'); b.type='button';
     if(!it.rows.length) b.className='sp-item sp-item--none';
     var nm=el('span','sp-item-t'); nm.appendChild(el('b',null,it.name)); nm.appendChild(el('i',null,it.kind));
     b.appendChild(nm);
     b.appendChild(el('span','sp-item-n', it.nospray? 'ملوش جدول رش' : (D.ph? '—' : (it.rows.length? ar(it.rows.length)+' مستحضر' : 'مفيش توصيات'))));
     b.addEventListener('click',function(){{show(it);}});
     list.appendChild(b);
   }});
   none.hidden = shown>0;
 }}
 function phRow(n){{
   var row=el('div','srow sp-ph');
   var m=el('div','s-main'); m.appendChild(el('b',null,'اسم المستحضر '+ar(n)+' — مثال')); m.appendChild(el('span','s-act','المادة الفعالة'));
   row.appendChild(m);
   [['التركيبة','—'],['المعدل','قيد المراجعة'],['أمان','—']].forEach(function(p){{
     var c=el('div','s-cell'); c.appendChild(el('span','lbl',p[0])); c.appendChild(el('span','val',p[1])); row.appendChild(c);
   }});
   return row;
 }}
 function show(it){{
   pick.hidden=true; tbl.hidden=false;
   if(it.nospray){{
     title.textContent=it.name;
     badge.textContent='مشكلة مش بترش — مفيش جدول مستحضرات';
     rowsB.innerHTML='';
     rowsB.appendChild(el('p','sp-empty','«'+it.name+'» مشكلة تغذية أو اضطراب نمو، مش مرض بيمشي عليه رش. العلاج والتسميد في الكارت بتاعها فوق في نفس الصفحة، ومفيش جدول مستحضرات ليها.'));
     var h1=document.getElementById('sp-hint'); h1.hidden=true;
     var nt=tbl.querySelector('.note'); if(nt)nt.hidden=true;
     tbl.scrollIntoView({{block:'start',behavior:'smooth'}});
     return;
   }}
   var nt0=tbl.querySelector('.note'); if(nt0)nt0.hidden=false;
   if(D.ph){{
     title.textContent=it.name; badge.textContent='مستحضرات مسجّلة — قيد المراجعة';
     rowsB.innerHTML='';
     for(var i=1;i<=3;i++) rowsB.appendChild(phRow(i));
     var h0=document.getElementById('sp-hint');
     h0.textContent='عدد المستحضرات والمعدلات هتظهر بعد المراجعة مع المصدر'; h0.hidden=false;
     tbl.scrollIntoView({{block:'start',behavior:'smooth'}});
     return;
   }}
   title.textContent=it.name;
   badge.textContent = it.rows.length? ar(it.rows.length)+' مستحضر مسجّل على الطماطم' : 'مفيش مستحضر مسجّل';
   rowsB.innerHTML='';
   if(!it.rows.length){{
     rowsB.appendChild(el('p','sp-empty','مفيش مستحضر مسجّل على الطماطم ضد «'+it.name+'» في جداول توصيات لجنة المبيدات ٢٠٢٦ — شوف قسم المكافحة الزراعية والحيوية في الكارت بتاعه فوق.'));
   }}
   it.rows.forEach(function(r){{
     var row=el('div','srow');
     var m=el('div','s-main'); m.appendChild(el('b',null,r[0])); if(r[1])m.appendChild(el('span','s-act',r[1]));
     row.appendChild(m);
     [['التركيبة',fmt(r[2])],['المعدل',r[3]],['أمان',r[4]?ar(r[4])+' يوم':'—'],['صفحة',r[5]?ar(r[5]):'—']].forEach(function(p){{
       if(!p[1])return;
       var c=el('div','s-cell'); c.appendChild(el('span','lbl',p[0])); c.appendChild(el('span','val',p[1])); row.appendChild(c);
     }});
     if(r[6]){{ var fn=el('p','sp-hint',r[6]); rowsB.appendChild(row); rowsB.appendChild(fn); }}
     else rowsB.appendChild(row);
   }});
   var hint=document.getElementById('sp-hint');
   if(it.rows.length>6){{hint.textContent='في '+ar(it.rows.length)+' مستحضر — اسحب جوه الجدول تشوف الباقي';hint.hidden=false;}}
   else{{hint.hidden=true;}}
   tbl.scrollIntoView({{block:'start',behavior:'smooth'}});
 }}
 function labels(open){{
   document.getElementById('sp-open-t').textContent='آفات وإصابات المحصول';
   document.getElementById('sp-open-s').textContent=open?'اختار المجموعة، وبعدها الإصابة، وتشوف جدول الرش بتاعها جواها (لو لها توصيات متحققة)':'اختار المجموعة، وبعدها الإصابة، وتشوف جدول الرش بتاعها جواها (لو لها توصيات متحققة)';
 }}
 openB.addEventListener('click',function(){{
   var isOpen=!body.hidden;
   if(isOpen){{body.hidden=true;openB.setAttribute('aria-expanded','false');labels(false);return;}}
   body.hidden=false; openB.setAttribute('aria-expanded','true'); labels(true);
   var dm=document.getElementById('sp-demo'); if(dm&&D.ph)dm.hidden=false;
   catsB.hidden=false; pick.hidden=true; tbl.hidden=true; curCat=null; renderCats();
 }});
 back.addEventListener('click',function(){{tbl.hidden=true;pick.hidden=false;renderList();pick.scrollIntoView({{block:'start',behavior:'smooth'}});}});
 document.getElementById('sp-catback').addEventListener('click',function(){{pick.hidden=true;tbl.hidden=true;catsB.hidden=false;curCat=null;renderCats();catsB.scrollIntoView({{block:'start',behavior:'smooth'}});}});
 q.addEventListener('input',renderList);
}})();
</script>
<style id="glass-3">
/* بانل جدول الرش — نفس اتجاه الزجاج الدخّاني */
.sp-card{{padding:12px 12px 10px!important}}
.sp-open{{width:100%;display:flex;align-items:center;gap:12px;text-align:right;cursor:pointer;background:linear-gradient(145deg,rgba(6,32,22,.66),rgba(6,32,22,.44))!important;border:1px solid rgba(255,255,255,.30)!important;border-radius:16px!important;padding:14px 14px!important;backdrop-filter:blur(18px);-webkit-backdrop-filter:blur(18px);box-shadow:0 14px 40px rgba(0,0,0,.32);color:#eef7b0!important}}
.sp-open:active{{transform:scale(.995)}}
.sp-ic{{flex:0 0 auto;width:42px;height:42px;border-radius:12px;display:grid;place-items:center;background:rgba(255,255,255,.12);border:1px solid rgba(255,255,255,.22);color:#eef7b0}}
.sp-ic svg{{width:22px;height:22px}}
.sp-tx{{flex:1 1 auto;display:grid;gap:2px}}
.sp-tx b{{font-size:16px;color:#fff!important}}
.sp-tx i{{font-size:12.5px;font-style:normal;color:#cfe0d4!important;line-height:1.6}}
.sp-go{{flex:0 0 auto;color:#cfe0d4;transform:rotate(-90deg)}}
.sp-go svg{{width:20px;height:20px}}
.sp-body{{margin-top:12px}}
.sp-cats{{display:grid;gap:9px}}
.sp-cats[hidden],.sp-pick[hidden],.sp-table[hidden],.sp-body[hidden]{{display:none!important}}
.sp-cat{{display:flex;align-items:center;gap:10px;width:100%;text-align:right;cursor:pointer;background:linear-gradient(145deg,rgba(6,32,22,.64),rgba(6,32,22,.42))!important;border:1px solid rgba(255,255,255,.26)!important;border-radius:14px!important;padding:15px 14px!important;color:#e8f2ea!important;box-shadow:0 10px 28px rgba(0,0,0,.26)}}
.sp-cat:active{{transform:scale(.995)}}
.sp-cat-t{{flex:1 1 auto;font-size:15.5px;font-weight:800;color:#fff!important}}
.sp-cat-n{{flex:0 0 auto;font-size:11.5px;font-weight:800;color:#0b2e22!important;background:#eef7b0;border-radius:999px;padding:4px 10px;white-space:nowrap}}
.sp-cat-go{{flex:0 0 auto;color:#cfe0d4;display:inline-flex}}
.sp-catrow{{display:flex;align-items:center;gap:10px;margin:0 0 10px}}
.sp-catrow b{{flex:1 1 auto;font-size:15px;color:#fff!important;min-width:0}}
.sp-search{{display:flex;align-items:center;gap:8px;background:rgba(255,255,255,.10);border:1px solid rgba(255,255,255,.22);border-radius:12px;padding:9px 11px;margin-bottom:10px}}
.sp-search svg{{width:17px;height:17px;color:#cfe0d4;flex:0 0 auto}}
.sp-search input{{flex:1 1 auto;border:0;background:transparent;outline:none;font:inherit;font-size:13.5px;color:#fff!important}}
.sp-search input::placeholder{{color:#a9c2b1}}
.sp-list{{display:grid;gap:7px;max-height:56vh;overflow:auto;padding:2px}}
.sp-item{{display:flex;align-items:center;gap:10px;width:100%;text-align:right;cursor:pointer;background:rgba(255,255,255,.07)!important;border:1px solid rgba(255,255,255,.18)!important;border-radius:12px!important;padding:11px 12px!important;color:#e8f2ea!important}}
.sp-item:hover{{background:rgba(255,255,255,.13)!important}}
.sp-item-t{{flex:1 1 auto;display:grid;gap:2px;min-width:0}}
.sp-item-t b{{font-size:14.5px;color:#fff!important}}
.sp-item-t i{{font-size:11.5px;font-style:normal;color:#b9cdbf!important}}
.sp-item-n{{flex:0 0 auto;font-size:11.5px;font-weight:800;color:#0b2e22!important;background:#eef7b0;border-radius:999px;padding:4px 9px;white-space:nowrap}}
.sp-item--none .sp-item-n{{background:rgba(255,255,255,.16);color:#dfe9e2!important}}
.sp-none{{font-size:13px;color:#dfe9e2!important;padding:10px 4px;margin:0}}
.sp-head{{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin:0 0 10px}}
.sp-head b{{font-size:16px;color:#fff!important;flex:1 1 auto;min-width:0}}
.sp-badge{{font-size:11.5px;font-weight:800;color:#0b2e22!important;background:#eef7b0;border-radius:999px;padding:4px 10px;white-space:nowrap}}
.sp-back{{display:inline-flex;align-items:center;gap:4px;cursor:pointer;background:rgba(255,255,255,.12)!important;border:1px solid rgba(255,255,255,.24)!important;border-radius:999px!important;padding:6px 11px!important;font:inherit;font-size:12px;font-weight:800;color:#eef7b0!important}}
.sp-back svg{{width:14px;height:14px}}
.sp-rows{{max-height:58vh;overflow:auto;padding:2px 2px 4px;-webkit-mask-image:linear-gradient(180deg,#000 0,#000 calc(100% - 26px),transparent 100%);mask-image:linear-gradient(180deg,#000 0,#000 calc(100% - 26px),transparent 100%)}}
.sp-demo{{font-size:11.5px;line-height:1.7;color:#ffe9a8!important;background:rgba(255,200,60,.13);border:1px solid rgba(255,200,60,.42);border-radius:12px;padding:9px 11px;margin:10px 0 0}}
.sp-demo b{{color:#fff3c4!important}}
.sp-ph{{border-style:dashed!important;opacity:.92}}
.sp-ph .val{{color:#cfe0d4!important}}
.sp-hint{{font-size:11.5px;font-weight:700;color:#b9cdbf!important;margin:2px 2px 8px;text-align:center}}
.sp-open[aria-expanded="true"] .sp-go{{transform:rotate(90deg)}}
.sp-empty{{font-size:13.5px;line-height:1.9;color:#e8f2ea!important;background:rgba(255,255,255,.07);border:1px dashed rgba(255,255,255,.24);border-radius:12px;padding:12px;margin:6px 0}}
@media(min-width:760px){{
 .sp-list{{grid-template-columns:1fr 1fr}}
}}
</style>'''

def main():
    import os
    preview = os.environ.get('SP_PREVIEW') == '1'
    items, total, withp, dropped = load()
    if preview:
        items = [{'id': it['id'], 'name': it['name'], 'kind': it['kind'], 'rows': []} for it in items]
        data = json.dumps({'ph': 1, 'items': items}, ensure_ascii=False, separators=(',', ':'))
        cnt = 'معاينة تصميم — البيانات قيد المراجعة'
    else:
        data = json.dumps({'items': items}, ensure_ascii=False, separators=(',', ':'))
        cnt = '{} مرض بمستحضرات مسجّلة · {} مستحضر — اختار المرض'.format(ar(withp), ar(total))
    block = MARKUP.format(cnt=cnt, data=data)
    if preview:
        block = block.replace('المعدلات من جداول توصيات لجنة المبيدات ٢٠٢٦ — راجع الملصق قبل الرش.',
                              'الأرقام هنا للشكل بس — المعدلات النهائية هتتأكد من جداول توصيات لجنة المبيدات قبل النشر.')
    s = open(PAGE, encoding='utf-8').read()
    m = SECTION_RE.search(s)
    if m:
        s = s[:m.start()] + block + s[m.end():]
    elif 'id="spray-panel"' in s:
        s = re.sub(r'<section class="blk" id="spray-panel">.*?<style id="glass-3">.*?</style>', lambda m: block, s, flags=re.S)
    else:
        sys.exit('مفيش قسم جدول الرش في الصفحة')
    open(PAGE, 'w', encoding='utf-8').write(s)
    print('ok: items={} withProducts={} rows={} droppedNameless={} blockBytes={}'.format(
        len(items), withp, total, dropped, len(block.encode())))

main()
