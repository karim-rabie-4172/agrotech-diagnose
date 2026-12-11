#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build the photo section: photos.html (crop buttons -> diseases -> full image)."""
import json, os, html
from PIL import Image

REPO = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(REPO, 'data')
OUTIMG = os.path.join(REPO, 'images', 'photos')
SRC = '/downloads'
BASE = 'https://karim-rabie-4172.github.io/agrotech-diagnose/'


def load(p):
    with open(os.path.join(DATA, p), encoding='utf-8') as f:
        return json.load(f)


content = load('crop-content.json')
photos = load('photos.json') if os.path.exists(os.path.join(DATA, 'photos.json')) else {}
groups = load('photo-groups.json') if os.path.exists(os.path.join(DATA, 'photo-groups.json')) else {}
KINDS = load('entry-kinds.json') if os.path.exists(os.path.join(DATA, 'entry-kinds.json')) else {}
KORDER = ['مرض فطري', 'بكتيريا', 'فيروس', 'نيماتودا', 'أكاروس', 'حشرة', 'نقص عنصري', 'فسيولوجي', 'اضطراب وراثي', 'اضطراب بيئي', 'سمية كيميائية', 'حشيشة', 'غير محدد']

HEAD = '''<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__ | اجرو تيك جروب | AgroTech Group</title>
<meta property="og:site_name" content="اجرو تيك جروب | AgroTech Group">
<meta property="og:title" content="__TITLE__ | اجرو تيك جروب">
<meta name="description" content="__DESC__">
<link rel="canonical" href="__BASE____FN__">
<meta name="theme-color" content="#0b2e22">
<link rel="icon" href="/agrotech-diagnose/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="/agrotech-diagnose/icons/agrotech-32.png">
<link rel="apple-touch-icon" href="/agrotech-diagnose/icons/agrotech-180.png">
<link rel="stylesheet" href="fonts/cairo.css?v=567">
<link rel="stylesheet" href="styles.css?v=567">
<style>
.pg-wrap{max-width:820px;margin:0 auto;padding:14px 14px 60px}
.pg-lead{font-size:14.5px;line-height:2;color:#3c4a42;margin:6px 0 14px}
.pg-lead a{color:#0b2e22}
.pg-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin:0 0 12px}
.pg-crops{display:none;grid-template-columns:repeat(3,1fr);gap:8px;margin:0 0 18px}
.pg-crops.on{display:grid}
.pg-group{background:rgba(11,46,34,.08)}
.pg-group.on{background:#0b2e22;color:#f4f1e6}
.pg-soon{font-size:12.5px;color:#7a857e;padding:8px 2px;line-height:1.9}
.pg-btn{display:block;text-align:center;padding:12px 6px;border-radius:14px;background:rgba(244,241,230,.92);border:1px solid rgba(11,46,34,.14);color:#0b2e22;font-weight:700;font-size:13.5px;line-height:1.5;cursor:pointer;font-family:inherit}
.pg-btn span{display:block;font-weight:400;font-size:10.5px;color:#6b7a72;margin-top:3px}
.pg-crop.on{background:#0b2e22;color:#f4f1e6}
.pg-crop.on span{color:#c9d3cc}
.pg-sec{display:none;margin:0 0 26px}
.pg-sec.on{display:block}
.pg-sectop{display:flex;align-items:baseline;gap:8px;margin:4px 0 10px}
.pg-sectop h2{font-size:18px;margin:0;color:#0b2e22}
.pg-cnt{font-size:11.5px;color:#6b7a72;background:rgba(244,241,230,.9);border:1px solid rgba(11,46,34,.12);border-radius:999px;padding:2px 9px}
.pg-search{width:100%;box-sizing:border-box;padding:11px 13px;border-radius:14px;border:1px solid rgba(11,46,34,.16);background:rgba(255,255,255,.85);font-family:inherit;font-size:14px;margin:0 0 10px;color:#0b2e22}
.pg-chips{display:flex;flex-wrap:wrap;gap:7px;margin:0 0 14px}
.pg-chip{display:inline-block;padding:7px 12px;border-radius:999px;background:rgba(244,241,230,.9);border:1px solid rgba(11,46,34,.14);color:#0b2e22;font-size:12.5px;font-weight:700;cursor:pointer;font-family:inherit}
.pg-chip.on{background:#0b2e22;color:#f4f1e6}
.pg-card{background:rgba(244,241,230,.55);border:1px solid rgba(11,46,34,.12);border-radius:18px;padding:11px;margin:0 0 16px}
.pg-card h2{font-size:15.5px;margin:9px 0 2px;color:#0b2e22;line-height:1.6}
.pg-sci{font-size:11.5px;color:#7a857e;margin:0 0 6px}
.pg-img{display:block;width:100%;height:auto;border-radius:14px;cursor:zoom-in;background:#fff}
.pg-row{font-size:13px;line-height:1.9;margin:7px 0 0;color:#28362e}
.pg-row b{color:#0b2e22}
.pg-tbl{width:100%;border-collapse:collapse;margin:9px 0 0;font-size:11.5px}
.pg-tbl th,.pg-tbl td{border:1px solid rgba(11,46,34,.12);padding:5px 4px;text-align:center}
.pg-tbl th{background:rgba(11,46,34,.06);font-weight:700}
.pg-kh{font-size:14.5px;margin:18px 0 10px;padding:7px 12px;border-radius:12px;background:rgba(11,46,34,.07);color:#0b2e22;display:inline-block}
.pg-empty{font-size:13px;color:#7a857e;text-align:center;padding:10px}
.pg-lb{position:fixed;inset:0;background:rgba(8,18,14,.95);display:none;z-index:9999;overflow:auto;padding:12px}
.pg-lb.on{display:block}
.pg-lb img{display:block;width:100%;height:auto;max-height:74vh;object-fit:contain;margin:0 auto 10px;border-radius:10px}
.pg-lb .pg-lbin{max-width:860px;margin:0 auto;color:#f2efe3;padding-bottom:40px}
.pg-lb h3{font-size:17px;margin:6px 0 8px}
.pg-lb p{font-size:13.5px;line-height:1.95;margin:6px 0}
.pg-lb .pg-x{position:sticky;top:0;float:left;background:rgba(244,241,230,.95);color:#0b2e22;border:0;border-radius:999px;width:38px;height:38px;font-size:20px;font-weight:700;cursor:pointer}
</style>
</head>
<body>
'''

TAIL = '''
<script>
(function(){
  var lb=document.getElementById('pg-lb');
  if(lb){
    var img=lb.querySelector('img'), t=lb.querySelector('h3'), sy=lb.querySelector('.pg-sym'), ct=lb.querySelector('.pg-ctl');
    window.pgOpen=function(card){
      if(!card) return;
      var src=card.querySelector('.pg-img').getAttribute('src');
      img.src=src; t.textContent=card.getAttribute('data-name')||'';
      sy.textContent='الأعراض: '+(card.getAttribute('data-sym')||'غير متوفر');
      ct.textContent='مقترحات مكافحة: '+(card.getAttribute('data-ctl')||'غير متوفر');
      lb.classList.add('on'); document.body.style.overflow='hidden';
    };
    window.pgClose=function(){lb.classList.remove('on'); document.body.style.overflow='';};
    document.addEventListener('click',function(e){
      if(e.target.closest('.pg-x')){pgClose();return;}
      var im=e.target.closest('.pg-img'); if(im){pgOpen(im.closest('.pg-card'));}
    });
  }
})();
</script>
</body>
</html>
'''

LIGHTBOX = '''<div class="pg-lb" id="pg-lb">
<div class="pg-lbin"><button class="pg-x" type="button">×</button>
<img alt=""><h3></h3><p class="pg-sym"></p><p class="pg-ctl"></p>
</div></div>'''


def head(title, desc, fn):
    return (HEAD.replace('__TITLE__', html.escape(title)).replace('__DESC__', html.escape(desc))
            .replace('__BASE__', BASE).replace('__FN__', fn))


def prep_image(src_name, crop_key, box=None):
    src = os.path.join(SRC, src_name)
    stem = os.path.splitext(os.path.basename(src_name))[0]
    d = os.path.join(OUTIMG, crop_key)
    os.makedirs(d, exist_ok=True)
    dst = os.path.join(d, stem + '.webp')
    im = Image.open(src).convert('RGB')
    if box:
        l, t, r, b = box
        im = im.crop((l, t, im.width - r, im.height - b))
    if im.width > 1400:
        im = im.resize((1400, round(im.height * 1400 / im.width)), Image.LANCZOS)
    im.save(dst, 'WEBP', quality=82, method=4)
    return 'images/photos/%s/%s.webp' % (crop_key, stem)


def entry_of(crop, eid):
    for x in content.get(crop, {}).get('entries', []):
        if x['id'] == eid:
            ov = (KINDS.get(crop) or {}).get(eid)
            if ov:
                x = dict(x); x['kind'] = ov
            return x
    return None


ACT_AR = load('active-ar.json') if os.path.exists(os.path.join(DATA, 'active-ar.json')) else {}


def act_cell(p):
    ar = (p.get('active_ar') or '').strip()
    if not ar:
        ar = ACT_AR.get((p.get('active') or '').strip().lower(), '')
    en = (p.get('active') or '').strip()
    if ar and en and ar != en:
        return '<b style="color:#12513a">%s</b><br><span style="font-size:10.5px;color:#8a938c">%s</span>' % (html.escape(ar), html.escape(en))
    if ar:
        return '<b style="color:#12513a">%s</b>' % html.escape(ar)
    return html.escape(en or '—')


def card(crop, eid, ph):
    e = entry_of(crop, eid)
    pe = e if e else entry_of(crop, 'products-no-pest')
    name = ph.get('title') or (e['name_ar'] if e else 'صورة')
    sym = ph.get('sym') or (e.get('symptoms') if e else '') or ''
    ctl = ph.get('ctl') or ''
    if not ctl and e:
        c = e.get('control') or {}
        parts = []
        for k, lbl in (('cultural', 'زراعية'), ('biological', 'حيوية'), ('chemical', 'كيميائية')):
            if c.get(k):
                parts.append('%s: %s' % (lbl, c[k]))
        ctl = ' | '.join(parts)
    ctl = ctl or ''
    prods = (pe.get('products') if pe else []) or []
    if not sym and not prods:
        sym = 'غير متوفر'
    if not ctl and not prods:
        ctl = 'غير متوفر'
    sci = (e.get('scientific') if e else '') or ''
    kind = (e.get('kind') if e else '') or 'غير محدد'
    kind = {'فطر': 'مرض فطري', 'فطري': 'مرض فطري', 'آفة حيوانية': 'حيوان'}.get(kind, kind)
    rel = ph.get('src') or prep_image(ph['img'], crop, ph.get('box'))
    rows = ''
    if prods:
        tr = ''.join(
            '<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (
                html.escape(str(p.get('trade', ''))), act_cell(p),
                html.escape(str(p.get('rate', '—'))), html.escape(str(p.get('phi', '—'))),
                html.escape(str(p.get('reg_no', ''))))
            for p in prods[:40])
        rows = ('<table class="pg-tbl"><tr><th>المستحضر</th><th>المادة الفعالة</th><th>المعدل</th>'
                '<th>PHI</th><th>رقم التسجيل</th></tr>%s</table>' % tr)
    txt = ' '.join([name, sym, ctl, kind, sci])
    return '''<article class="pg-card" id="d-{eid}" data-kind="{kind}" data-txt="{txt}" data-name="{name}" data-sym="{sym_a}" data-ctl="{ctl_a}">
<img class="pg-img" src="{src}" alt="{alt}" loading="lazy" decoding="async">
<h2>{name}</h2>{sci_line}
{sym_p}{ctl_p}
{rows}
</article>'''.format(eid=eid, name=html.escape(name), sym=html.escape(sym), ctl=html.escape(ctl),
                     sym_a=html.escape(sym, quote=True), ctl_a=html.escape(ctl, quote=True),
                     src=rel, alt=html.escape(ph.get('alt') or name), rows=rows,
                     kind=html.escape(kind, quote=True),
                     sym_p=('<p class="pg-row"><b>الأعراض:</b> %s</p>' % html.escape(sym).replace('\n','<br>')) if sym else '',
                     ctl_p=('<p class="pg-row"><b>مقترحات مكافحة:</b> %s</p>' % html.escape(ctl)) if ctl else '',
                     sci_line=('<p class="pg-sci">%s</p>' % html.escape(sci)) if sci else '',
                     txt=html.escape(txt, quote=True))


SEC_TPL = '''<section class="pg-sec" id="c-{crop}">
<div class="pg-sectop"><h2>{nm}</h2><span class="pg-cnt">{n} صورة</span></div>
<input class="pg-search" type="search" placeholder="ابحث في {nm}…" aria-label="بحث">
<div class="pg-chips">{chips}</div>
<div class="pg-cards">{cards}</div>
<p class="pg-empty" hidden>مفيش نتايج مطابقة.</p>
</section>'''

HUB_JS = '''<script>
(function(){
 var secs=[].slice.call(document.querySelectorAll('.pg-sec'));
 var crops=[].slice.call(document.querySelectorAll('.pg-crop'));
 var grps=[].slice.call(document.querySelectorAll('.pg-group'));
 var rows=[].slice.call(document.querySelectorAll('.pg-crops'));
 function setG(g){
   rows.forEach(function(r){r.classList.toggle('on', r.getAttribute('data-g')===g);});
   grps.forEach(function(b){b.classList.toggle('on', b.getAttribute('data-g')===g);});
 }
 function clearAll(){
   rows.forEach(function(r){r.classList.remove('on');});
   grps.forEach(function(b){b.classList.remove('on');});
   secs.forEach(function(s){s.classList.remove('on');});
   crops.forEach(function(b){b.classList.remove('on');});
   if(history.replaceState){history.replaceState(null,'',location.pathname);}
 }
 function showGroup(g,scroll){
   setG(g);
   secs.forEach(function(s){s.classList.remove('on');});
   crops.forEach(function(b){b.classList.remove('on');});
   if(history.replaceState){history.replaceState(null,'',g?('?g='+encodeURIComponent(g)):location.pathname);}
   if(scroll){var t=document.querySelector('.pg-crops[data-g="'+g+'"]'); if(t){window.scrollTo({top:t.getBoundingClientRect().top+window.pageYOffset-70,behavior:'smooth'});}}
 }
 function showCrop(c,scroll){
   secs.forEach(function(s){s.classList.toggle('on', s.id==='c-'+c);});
   crops.forEach(function(b){b.classList.toggle('on', b.getAttribute('data-crop')===c);});
   var g=null;
   crops.forEach(function(b){if(b.getAttribute('data-crop')===c){var r=b.closest('.pg-crops'); if(r)g=r.getAttribute('data-g');}});
   if(g)setG(g);
   if(history.replaceState){history.replaceState(null,'',(g?'?g='+encodeURIComponent(g)+'&':'?')+'c='+encodeURIComponent(c));}
   if(scroll){var t=document.getElementById('c-'+c); if(t){window.scrollTo({top:t.getBoundingClientRect().top+window.pageYOffset-70,behavior:'smooth'});}}
 }
 grps.forEach(function(b){b.addEventListener('click',function(){
   var g=b.getAttribute('data-g');
   if(b.classList.contains('on')){
     clearAll();
   } else { showGroup(g,true); }
 });});
 crops.forEach(function(b){b.addEventListener('click',function(){
   var c=b.getAttribute('data-crop');
   if(b.classList.contains('on')){b.classList.remove('on');secs.forEach(function(s){s.classList.remove('on')});}
   else{showCrop(c,true);}
 });});
 secs.forEach(function(sec){
   var q=sec.querySelector('.pg-search'), cards=[].slice.call(sec.querySelectorAll('.pg-card')), kf='';
   var chips=[].slice.call(sec.querySelectorAll('[data-kf]'));
   function filt(){
     var v=(q.value||'').trim(), n=0;
     cards.forEach(function(cd){
       var okT=!v || (cd.getAttribute('data-txt')||'').indexOf(v)>-1;
       var okK=!kf || cd.getAttribute('data-kind')===kf;
       var ok=okT&&okK; cd.hidden=!ok; if(ok)n++;
     });
     var e=sec.querySelector('.pg-empty'); if(e)e.hidden=(n>0);
   }
   if(q)q.addEventListener('input',filt);
   chips.forEach(function(ch){ch.addEventListener('click',function(){
     var k=ch.getAttribute('data-kf'); kf=(kf===k)?'':k;
     chips.forEach(function(x){x.classList.toggle('on', x.getAttribute('data-kf')===kf);}); filt();});});
 });
 var u=new URLSearchParams(location.search);
 var c=u.get('c'), g=u.get('g');
 if(c && document.getElementById('c-'+c)){showCrop(c,false);}
 else if(g && document.querySelector('.pg-group[data-g="'+g+'"]')){showGroup(g,false);}
 else {clearAll();}
 var d=u.get('d');
 if(d && window.pgOpen){var card=document.getElementById('d-'+d); if(card){var p=card.closest('.pg-sec'); if(p){p.classList.add('on');} pgOpen(card);}}
})();
</script>'''


def hub_page():
    gkeys = [g for g in ('veg', 'fruit', 'field') if g in groups]
    gbtns = ''.join('<button type="button" class="pg-btn pg-group" data-g="%s">%s</button>'
                    % (g, html.escape(groups[g]['name'])) for g in gkeys)
    cropbtns = {}
    secs = ''
    for g in gkeys:
        btns = ''
        for crop in groups[g]['crops']:
            if not photos.get(crop):
                continue
            nm = html.escape(content[crop].get('name_ar', crop))
            items = photos[crop]
            byentry = {}
            for ph in items:
                byentry.setdefault(ph['entry'], []).append(ph)
            def kindof(eid):
                k = entry_of(crop, eid)
                kk = (k.get('kind') if k else '') or 'غير محدد'
                return {'فطر': 'مرض فطري', 'فطري': 'مرض فطري', 'آفة حيوانية': 'حيوان'}.get(kk, kk)
            groups_map = {}
            for e in byentry:
                groups_map.setdefault(kindof(e), []).extend(card(crop, e, ph) for ph in byentry[e])
            cards = ''
            for kk in KORDER + [k for k in groups_map if k not in KORDER]:
                if kk in groups_map and groups_map[kk]:
                    cards += '<h3 class="pg-kh">%s</h3>' % html.escape(kk) + ''.join(groups_map[kk])
            kinds = []
            for k in KORDER + list(groups_map):
                if k in groups_map and k not in kinds:
                    kinds.append(k)
            chips = ''.join('<button type="button" class="pg-chip" data-kf="%s">%s</button>'
                            % (html.escape(k, quote=True), html.escape(k)) for k in kinds)
            btns += ('<button type="button" class="pg-btn pg-crop" data-crop="%s">%s<span>%d صورة</span></button>'
                     % (crop, nm, len(items)))
            secs += SEC_TPL.format(crop=crop, nm=nm, n=len(items), chips=chips, cards=cards)
        if not btns:
            btns = '<p class="pg-soon">الصور بتتضاف على مراحل.</p>'
        cropbtns[g] = btns

    body = '<div class="pg-wrap">'
    body += '<p class="pg-lead"><a href="index.html">الرئيسية</a> · صور الأمراض</p>'
    body += '<h1 style="font-size:21px;margin:0 0 4px">صور الأمراض</h1>'
    body += ('<p class="pg-lead">اختار القسم، بعدها المحصول، بعدها المرض. '
             'اضغط على أي صورة تفتح بالحجم الكامل ومعاها الأعراض ومقترحات المكافحة.</p>')
    body += '<div class="pg-grid">%s</div>' % gbtns
    for g in gkeys:
        body += '<div class="pg-crops" data-g="%s">%s</div>' % (g, cropbtns[g])
    body += '<div class="pg-secs">%s</div>' % secs
    body += '<p class="pg-lead" style="margin-top:22px;font-size:12.5px"><a href="image-credits.html">حقوق الصور</a></p>'
    body += LIGHTBOX
    body += HUB_JS
    body += '</div>'
    return head('صور الأمراض', 'صور أمراض المحاصيل مع الأعراض ومقترحات المكافحة.', 'photos.html') + body + TAIL



def credits_page():
    cr = load('credits.json') if os.path.exists(os.path.join(DATA, 'credits.json')) else {}
    rows = ''
    for k in sorted(cr):
        c = cr[k]
        rows += ('<tr><td style="text-align:right">%s</td><td>%s</td><td>%s</td><td><a href="%s" rel="nofollow noopener" target="_blank">الصفحة</a></td></tr>'
                 % (html.escape(c.get('file') or k), html.escape(c.get('artist') or 'غير معروف'),
                    html.escape(c.get('lic') or 'غير محدد'), html.escape(c.get('page') or '#')))
    body = '<div class="pg-wrap">'
    body += '<p class="pg-lead"><a href="index.html">الرئيسية</a> · حقوق الصور</p>'
    body += '<h1 style="font-size:21px;margin:0 0 6px">حقوق الصور</h1>'
    body += ('<p class="pg-lead">الصور الخارجية المستخدمة في قسم صور الأمراض، بأسماء مصوريها ورخصها.</p>')
    body += ('<table class="pg-tbl"><tr><th>الملف</th><th>المصور / الجهة</th><th>الرخصة</th><th>المصدر</th></tr>%s</table>' % rows)
    body += '</div>'
    return head('حقوق الصور', 'أسماء المصورين ورخص الصور المستخدمة.', 'image-credits.html') + body + TAIL

if __name__ == '__main__':
    os.makedirs(OUTIMG, exist_ok=True)
    with open(os.path.join(REPO, 'photos.html'), 'w', encoding='utf-8') as f:
        f.write(hub_page())
    with open(os.path.join(REPO, 'image-credits.html'), 'w', encoding='utf-8') as f:
        f.write(credits_page())
    print('wrote photos.html + image-credits.html')
    print('photos:', {k: len(v) for k, v in photos.items() if v})
