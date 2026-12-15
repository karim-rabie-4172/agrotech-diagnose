# -*- coding: utf-8 -*-
"""Build preview/gallery.html (المعرض) from the real photo library in data/gallery.json."""
import io, json, os, re, html

ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)

gal = json.load(io.open('data/gallery.json', encoding='utf-8'))
crops = json.load(io.open('data/crops.json', encoding='utf-8'))
KEY = {c['name']: c['key'] for c in crops}

TYPES = ['فطري', 'حشري', 'حشائش', 'أكاروس', 'نيماتودا', 'نقص عناصر', 'فيروسي', 'غير مصنّف']
from collections import Counter
cnt = Counter(g.get('type') or 'غير مصنّف' for g in gal)
order = [t for t in TYPES if cnt.get(t)] + [t for t in cnt if t not in TYPES]

TCHIP = {'فطري': 'g', 'حشري': 'o', 'حشائش': 'd', 'أكاروس': 'o', 'نيماتودا': 'd',
         'نقص عناصر': 'g', 'فيروسي': 'o', 'غير مصنّف': 'd'}

e = lambda s: html.escape(s or '', quote=True)

pills = ['<button class="pl on" type="button" data-f="all">الكل <b class="n">%d</b></button>' % len(gal)]
for t in order:
    pills.append('<button class="pl" type="button" data-f="%s">%s <b class="n">%d</b></button>'
                 % (e(t), e(t), cnt[t]))

cards = []
for gi, g in enumerate(gal):
    t = g.get('type') or 'غير مصنّف'
    crop = (g.get('crops') or [''])[0]
    key = KEY.get(crop, '')
    img = g['img']
    src = '../' + img
    cap = g['name'] + (' — ' + crop if crop else '')
    link = ('<a class="gcrop" href="crop-%s.html">%s</a>' % (key, e(crop))) if key else \
           ('<span class="gcrop">%s</span>' % e(crop) if crop else '')
    cards.append(
        '<article class="gc" data-t="%s" data-name="%s">'
        '<button class="gimg" type="button" data-full="%s" data-cap="%s" aria-label="تكبير الصورة">'
        '<img src="%s" alt="%s" loading="%s" decoding="async"></button>'
        '<div class="gmeta"><b>%s</b><span class="grow"><i class="tch %s">%s</i>%s</span></div>'
        '</article>' % (e(t), e(g['name'] + ' ' + crop), e(src), e(cap), e(src), e(cap), ('eager' if gi < 24 else 'lazy'),
                        e(g['name']), TCHIP.get(t, 'd'), e(t), link))

BODY = """<section class="ph-hero"><div class="wrap">
  <div class="bc">الرئيسية <span>/</span> المعرض</div>
  <h1>المعرض</h1>
  <p>%d صورة حقيقية لأعراض الأمراض والآفات والحشائش ونقص العناصر على محاصيلنا — من صور مكتبة اجرو تيك جروب، مع اسم الحالة والمحصول.</p>
</div></section>

<section class="pg"><div class="wrap">
  <div class="tools">
    <div class="pills" id="gpills">%s</div>
    <form class="csearch" role="search" onsubmit="return false">
      <input type="search" id="gq" placeholder="ابحث باسم المرض أو المحصول…" aria-label="ابحث في المعرض">
      <button type="submit" aria-label="ابحث"><svg viewBox="0 0 24 24"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.6-3.6"/></svg></button>
    </form>
  </div>
  <div class="ggrid" id="ggrid">
%s
  </div>
  <div class="empty" id="gempty">مفيش صور مطابقة للبحث.</div>
  <div class="pager" id="gpager"></div>
</div></section>

<div class="lb" id="lb" hidden><button class="lbx" type="button" aria-label="إغلاق">&#215;</button>
  <figure><img id="lbi" alt=""><figcaption id="lbc"></figcaption></figure></div>
""" % (len(gal), ''.join(pills), '\n'.join(cards))

STYLE = """<style>.pg{padding:26px 0 34px}
.tools{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:16px}
.pills{display:flex;gap:8px;flex-wrap:wrap;min-width:0}
.pl{height:36px;padding:0 14px;border-radius:8px;border:1px solid var(--ln);background:#fff;color:#22331F;font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;flex:0 0 auto;white-space:nowrap}
.pl b{font-weight:800;color:#7C8B74;margin-inline-start:3px}
.pl.on{background:var(--g);border-color:var(--g);color:#fff}
.pl.on b{color:#D8E7CC}
.csearch{margin-inline-start:auto;display:flex;align-items:center;gap:6px;background:#fff;border:1px solid var(--ln);border-radius:999px;padding:3px 6px 3px 3px;width:280px}
.csearch input{flex:1;min-width:0;border:0;background:transparent;font:inherit;font-size:12.5px;font-weight:600;padding:0 8px;outline:none}
.csearch button{width:30px;height:30px;border-radius:50%;border:0;background:var(--o);display:flex;align-items:center;justify-content:center;cursor:pointer}
.csearch svg{width:15px;height:15px;stroke:#fff;fill:none;stroke-width:2.2}
.ggrid{display:grid;grid-template-columns:repeat(4,1fr);gap:14px}
.gc{border:1px solid var(--ln);border-radius:12px;background:#fff;overflow:hidden;display:flex;flex-direction:column;height:100%}
.gimg{display:block;width:100%;padding:0;border:0;background:#EEF3E8;cursor:zoom-in;aspect-ratio:4/3;overflow:hidden}
.gimg img{width:100%;height:100%;object-fit:cover;display:block;transition:transform .25s}
.gimg:hover img{transform:scale(1.04)}
.gmeta{padding:9px 12px 11px;display:flex;flex-direction:column;gap:6px}
.gmeta b{font-size:12.5px;font-weight:900;color:#16281A;line-height:1.45;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.grow{display:flex;align-items:center;gap:6px;flex-wrap:wrap}
.tch{font-style:normal;font-size:10px;font-weight:800;padding:2px 7px;border-radius:5px;color:#fff}
.tch.g{background:#3F6B2C}.tch.o{background:#E8710A}.tch.d{background:#8A6D1F}
.gcrop{font-size:11px;font-weight:800;color:#4C5B46;text-decoration:none;border-bottom:1px dotted #C9D6BF}
a.gcrop:hover{color:var(--o);border-color:var(--o)}
.pager{display:flex;align-items:center;justify-content:center;gap:7px;margin-top:22px;flex-wrap:wrap}
.pager button{min-width:34px;height:34px;border-radius:8px;border:1px solid var(--ln);background:#fff;color:#22331F;font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;padding:0 8px}
.pager button.on{background:var(--g);border-color:var(--g);color:#fff}
.pager button[disabled]{opacity:.45;cursor:default}
.empty{padding:40px 0;text-align:center;color:#5A6852;font-size:13.5px;display:none}
.lb{position:fixed;inset:0;z-index:200;background:rgba(10,20,12,.86);display:flex;align-items:center;justify-content:center;padding:24px}
.lb[hidden]{display:none}
.lb figure{margin:0;max-width:min(1100px,94vw);max-height:90vh;display:flex;flex-direction:column;gap:10px}
.lb img{max-width:100%;max-height:78vh;object-fit:contain;border-radius:10px;background:#0d1a10}
.lb figcaption{color:#EAF2E4;font-size:13px;font-weight:700;text-align:center}
.lbx{position:absolute;top:16px;inset-inline-end:18px;width:40px;height:40px;border-radius:50%;border:0;background:rgba(255,255,255,.14);color:#fff;font-size:22px;line-height:1;cursor:pointer}
@media (max-width:1100px){.ggrid{grid-template-columns:repeat(3,1fr)}}
@media (max-width:900px){.ggrid{grid-template-columns:repeat(2,1fr)}}
@media (max-width:640px){
  .ggrid{grid-template-columns:repeat(2,1fr);gap:10px}
  .pills{flex-wrap:nowrap;overflow-x:auto;gap:6px;width:100%;padding-bottom:2px;scrollbar-width:none}
  .pills::-webkit-scrollbar{display:none}
  .pl{height:32px;padding:0 11px;font-size:11.5px}
  .csearch{width:100%;margin-inline-start:0}
  .gmeta{padding:7px 9px 9px}
  .gmeta b{font-size:11.5px}
}
</style>"""

JS = """<script>
(function(){
  var PER=24,grid=document.getElementById('ggrid'),cards=[].slice.call(grid.children),
      pager=document.getElementById('gpager'),empty=document.getElementById('gempty'),
      q=document.getElementById('gq'),pills=document.getElementById('gpills'),
      f='all',page=1,shown=cards;
  function norm(s){return (s||'').replace(/[\\u0623\\u0625\\u0622]/g,'\\u0627').replace(/\\u0629/g,'\\u0647').replace(/\\u0649/g,'\\u064a').replace(/[\\u064b-\\u0652]/g,'').toLowerCase();}
  function apply(){
    var t=norm(q.value.trim());
    shown=cards.filter(function(c){
      if(f!=='all'&&c.getAttribute('data-t')!==f)return false;
      if(t&&norm(c.getAttribute('data-name')).indexOf(t)<0)return false;
      return true;
    });
    page=1;render();
  }
  function render(){
    var pages=Math.max(1,Math.ceil(shown.length/PER));
    if(page>pages)page=pages;
    cards.forEach(function(c){c.style.display='none';});
    shown.slice((page-1)*PER,page*PER).forEach(function(c){c.style.display='';});
    empty.style.display=shown.length?'none':'block';
    pager.innerHTML='';
    if(pages<2)return;
    function btn(label,p,dis,on){var b=document.createElement('button');b.type='button';b.textContent=label;if(dis)b.disabled=true;if(on)b.className='on';b.onclick=function(){page=p;render();window.scrollTo({top:grid.offsetTop-120,behavior:'smooth'});};pager.appendChild(b);}
    btn('\\u2039',page-1,page===1);
    for(var i=1;i<=pages;i++){if(i===1||i===pages||Math.abs(i-page)<=1){btn(i,i,false,i===page);}else if(Math.abs(i-page)===2){var s=document.createElement('span');s.textContent='\\u2026';s.style.cssText='color:#7C8B74;font-size:12px;padding:0 2px';pager.appendChild(s);}}
    btn('\\u203a',page+1,page===pages);
  }
  pills.addEventListener('click',function(e){var b=e.target.closest('.pl');if(!b)return;
    [].forEach.call(pills.children,function(x){x.classList.remove('on');});b.classList.add('on');
    f=b.getAttribute('data-f');apply();});
  q.addEventListener('input',apply);
  var lb=document.getElementById('lb'),lbi=document.getElementById('lbi'),lbc=document.getElementById('lbc');
  grid.addEventListener('click',function(e){var b=e.target.closest('.gimg');if(!b)return;
    lbi.src=b.getAttribute('data-full');lbi.alt=b.getAttribute('data-cap');lbc.textContent=b.getAttribute('data-cap');
    lb.hidden=false;});
  lb.addEventListener('click',function(){lb.hidden=true;lbi.src='';});
  document.addEventListener('keydown',function(e){if(e.key==='Escape')lb.hidden=true;});
  apply();
})();
</script>"""

src = io.open('preview/crops.html', encoding='utf-8').read()
src = src.replace('<title>دليل المحاصيل — اجرو تيك جروب | AgroTech Group</title>',
                  '<title>المعرض — اجرو تيك جروب | AgroTech Group</title>')
src = re.sub(r'<meta name="description" content="[^"]*">',
             '<meta name="description" content="معرض اجرو تيك جروب: %d صورة حقيقية لأعراض الأمراض والآفات والحشائش ونقص العناصر على المحاصيل، مع اسم الحالة والمحصول.">'
             % len(gal), src, count=1)
src = re.sub(r'<style>.*?</style>', lambda m: STYLE, src, count=1, flags=re.S)
a = src.index('<section class="ph-hero">'); b = src.index('<div class="tb tb-bot">')
src = src[:a] + BODY + '\n' + src[b:]
src = re.sub(r'<script>\s*\(function\(\)\{\s*var PER=12.*?</script>', lambda m: JS, src, count=1, flags=re.S)
src = src.replace('<a href="gallery.html">المعرض</a>', '<a class="on" href="gallery.html">المعرض</a>')

io.open('preview/gallery.html', 'w', encoding='utf-8').write(src)
print('wrote preview/gallery.html', len(src), 'bytes;', len(gal), 'photos;', len(order), 'types')
print('crop-linked:', sum(1 for g in gal if KEY.get((g.get('crops') or [''])[0], '')))
