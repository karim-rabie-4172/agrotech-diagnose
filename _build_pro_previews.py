"""Build local side-by-side layout previews without modifying their original pages."""
import json, re
from urllib.parse import urlencode, urlparse, parse_qs
from bs4 import BeautifulSoup
from html import escape as e
from pathlib import Path as P
from _agro_pro_data import ar, data, diagnosis_groups, stats


def read(p): return P(p).read_text(encoding='utf-8')
pro = read('crops-pro.html')
head, rem = pro.split('<body>',1)
header = rem.split('<main class="cp-page">',1)[0]
footer = rem.split('</main>',1)[1].split('<script>\n(() => {',1)[0]
common = stats()
search = '''<form class="cp-search" action="search.html" role="search" aria-label="البحث في الموقع">
<input type="search" name="q" placeholder="دور على محصول أو مرض أو مستحضر" aria-label="دور على محصول أو مرض أو مستحضر" required><button type="submit"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="10.5" cy="10.5" r="5.5"/><path d="m15 15 4 4"/></svg>بحث</button></form>'''
arrow = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M19 12H5m6-6-6 6 6 6"/></svg>'

def card(name, subtitle, img, href=None, group=None, desc=None):
    attrs = f'a href="{e(href)}"' if href else f'button type="button" data-am-group="{e(group)}" aria-controls="am-nav"'
    tag = attrs.split()[0]
    assert P(img).is_file(), img
    return f'''<li><{attrs} class="cp-card"><img src="{img}" width="320" height="200" alt=""><div class="cp-card-info"><h3>{e(name)}</h3><span class="cp-count">{e(subtitle)}</span><span class="cp-arrow">{arrow}</span>{f'<p class="pro-card-desc">{e(desc)}</p>' if desc else ''}</div></{tag}></li>'''


def page(key,title,badge,lead,body,scripts='',actions='',stats=common,search_form=search):
    h = re.sub(r'<title>.*?</title>',f'<title>{e(title)} | اجرو تيك جروب</title>',head)
    h = re.sub(r'<meta name="description"[^>]+>',f'<meta name="description" content="{e(lead)}">\n<meta name="robots" content="noindex">',h)
    h = h.replace('</head>','<link rel="stylesheet" href="pro-previews.css">\n</head>')
    stat_html = ''.join(f'<li><strong>{ar(n)}</strong><span>{e(l)}</span></li>' for n,l in stats)
    shell = f'''{h}<body>{header}<main class="cp-page pro-{key}">
  <section class="cp-hero" aria-labelledby="pro-title"><div class="cp-inner"><span class="cp-eyebrow"><i aria-hidden="true"></i>{e(badge)}</span><h1 id="pro-title">{e(title)}</h1><p>{e(lead)}</p>{search_form}{actions}</div></section>
  <div class="cp-inner cp-content"><ul class="cp-stats" aria-label="أرقام أجرو تيك">{stat_html}</ul>{body}</div>
</main>{footer}{scripts}\n</body>\n</html>'''
    P(f'{key}-pro.html').write_text(shell,encoding='utf-8')

nav=diagnosis_groups(); group_imgs={'fruit':'images/heroes/mango.jpg','veg':'images/heroes/tomato.jpg','field':'images/heroes/wheat.jpg'}
gc=''.join(card(g['title'],f'{ar(len(g["crops"]))} محصول',group_imgs[g['key']],group=g['key']) for g in nav)
am_body='''<section class="cp-directory" aria-labelledby="pro-sections"><div class="cp-directory-head"><h2 id="pro-sections">تصفّح الأمراض حسب المحصول</h2></div><ul class="cp-grid" id="pro-am-groups">'''+gc+'''</ul><div id="am-nav" hidden></div><p class="cp-announce" aria-live="polite" id="pro-am-status"></p></section>'''
# Reuse exactly the original indexed crop and card destinations, with semantic interactive cards and breadcrumb navigation.
nav_js='''<script>
(() => {
const groups = NAV_DATA;
const start = document.getElementById('pro-am-groups'), detail = document.getElementById('am-nav'), announce = document.getElementById('pro-am-status');
let group = null, crop = null, type = null;
function item(tag, value, className) {const el=document.createElement(tag); if(value) el.textContent=value; if(className) el.className=className; return el;}
function build(){
  start.hidden=!!group; detail.hidden=!group; detail.replaceChildren();
  if(!group){announce.textContent='كل أقسام المحاصيل'; start.querySelector('button').focus({preventScroll:true}); return;}
  const crumbs=item('nav',null,'pro-am-crumbs'); crumbs.setAttribute('aria-label','التنقل في دليل الأمراض');
  function step(label,fn){const b=item('button',label,'pro-secondary'); b.type='button'; b.addEventListener('click',fn); crumbs.append(b);}
  step('كل الأقسام',()=>{group=crop=type=null;build()});
  step(group.title,()=>{crop=type=null;build()});
  if(crop) step(crop.ar,()=>{type=null;build()});
  const title=item('h3',type?type.title:crop?'أنواع الإصابة في '+crop.ar:'اختار المحصول'); title.tabIndex=-1;
  detail.append(crumbs,title); announce.textContent=title.textContent;
  const grid=item('ul',null,type?'cp-grid pro-am-list':crop?'cp-grid pro-am-types':'cp-grid');
  const entries=type?type.items:crop?crop.types:group.crops;
  for(const entry of entries){
    const li=item('li');
    const b=item(type?'a':'button',null,'cp-card');
    if(type){b.href='crop-'+crop.key+'.html#'+entry.a;}
    else {b.type='button'; b.addEventListener('click',()=>{if(crop)type=entry;else crop=entry;build()});}
    if(!crop){const image=item('img'); image.src='images/heroes/'+entry.key+'.jpg'; image.alt=''; image.width=320; image.height=200; image.loading='lazy'; b.append(image);}
    const info=item('div',null,'cp-card-info'); info.append(item('span',type?entry.n:crop?entry.title:entry.ar,'pro-am-card-title'));
    if(!type){const n=crop?entry.items.length:entry.n; info.append(item('span',n.toLocaleString('ar-EG')+' بطاقة','cp-count'));}
    if(!crop){const go=item('span','افتح المحصول','cp-crop-action'); info.append(go);}
    b.append(info); li.append(b); grid.append(li);
  }
  detail.append(grid); title.focus({preventScroll:true});
}
start.addEventListener('click',event=>{const b=event.target.closest('button[data-am-group]'); if(b){group=groups.find(x=>x.key===b.dataset.amGroup);build()}});
})();
</script>'''.replace('NAV_DATA',json.dumps(nav,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c'))
page('amrad','دليل الأمراض والآفات','تشخيص بالصورة والعَرَض','تصفّح الأعراض وبرامج المكافحة والمواد الفعالة المسجّلة لكل محصول.',am_body,nav_js)

def local_search(placeholder, target):
    return search.replace('action="search.html"','action="#'+target+'"').replace('دور على محصول أو مرض أو مستحضر',placeholder).replace('name="q"','name="q" id="pro-query"')

filter_js='''<script>
(() => {
  const form=document.querySelector('.cp-search'), q=document.getElementById('pro-query');
  const grid=document.querySelector('.pro-filter-grid'), results=document.querySelector('.pro-filter-status'), more=document.querySelector('.pro-more');
  const cards=[...grid.children], limit=12; let shown=limit;
  const normalize=s=>window.AgroSearch?window.AgroSearch.norm(s):s.toLowerCase().normalize('NFD').replace(/[\\u064b-\\u065f\\u0670]/g,'').replace(/[أإآ]/g,'ا').replace(/ى/g,'ي').trim();
  function render(){const v=normalize(q.value); const tokens=v.split(/\\s+/).filter(Boolean); const matched=cards.filter(c=>{const text=normalize(c.dataset.search||c.textContent);return tokens.every(t=>text.includes(t));});const view=new Set(matched.slice(0,shown));cards.forEach(c=>c.hidden=!view.has(c));more.hidden=shown>=matched.length;results.textContent=v?(matched.length?matched.length.toLocaleString('ar-EG')+' نتيجة':'مفيش نتائج. جرّب كلمة تانية.') : '';}
  q.addEventListener('input',()=>{shown=limit;render()});
  form.addEventListener('submit',event=>{event.preventDefault(); render(); document.querySelector('.cp-directory').scrollIntoView({block:'start'});});
  more.addEventListener('click',()=>{shown+=limit;render();});
  const pre=new URLSearchParams(location.search).get(grid.closest('.pro-actives')?'a':'q');if(pre)q.value=pre;
  render();
})();
</script>'''

def directory(title,cards):
    return f'''<section class="cp-directory" id="pro-results" aria-labelledby="pro-sections"><div class="cp-directory-head"><h2 id="pro-sections">{e(title)}</h2></div><p class="pro-filter-status" aria-live="polite"></p><ul class="cp-grid pro-filter-grid">{''.join(cards)}</ul><button type="button" class="pro-secondary pro-more" hidden>عرض المزيد</button></section>'''

a=BeautifulSoup(read('actives.html'),'html.parser')
active_links = [card(x.get_text(' ',strip=True),'',img,href=x['href']) for x,img in zip(a.select('.gh-btns a'),['images/home/sec-products.webp','images/heroes-sec/library.webp'])]
active_cards=[]
for key,aliases in data('actives-ar').items():
    assert aliases
    href='actives.html?'+urlencode({'a':key})
    active_cards.append(f'<li data-search="{e(" ".join([key,*aliases]))}"><a class="cp-card pro-text-card" href="{e(href)}"><div class="cp-card-info"><h3>{e(aliases[0])}</h3><span class="cp-count" dir="ltr">{e(key)}</span><span class="cp-arrow">{arrow}</span></div></a></li>')
lookup_script='''<script src="js/agro-search.js?v=567"></script><script>
(() => {
 const AS=window.AgroSearch, q=document.getElementById('pro-query'), out=document.getElementById('pro-db-results');
 if(!AS||!q||!out)return;
 const act=out.dataset.scope==='actives'; let ready=false, handle;
 function result(){const term=q.value.trim(); if(!ready||AS.norm(term).length<2){out.hidden=true;out.replaceChildren();return;}
 const r=AS.searchBlock(term,act?{products:false}:undefined);
 let table='';
 if(act){const hits=AS.rows(term,400), groups=new Map();for(const row of hits){if(!groups.has(row.active))groups.set(row.active,[]);groups.get(row.active).push(row);}
 const esc=AS.esc; const title='الأسماء التجارية في جداول الموقع';
 if(hits.length) table='<h3>'+title+'</h3>'+[...groups.entries()].slice(0,25).map(([name,rows])=>'<details><summary>'+esc(name)+' · '+rows.length.toLocaleString('ar-EG')+'</summary><ul>'+rows.map(row=>'<li><b>'+esc(row.trade)+'</b><span>'+esc(row.crop)+' · '+esc(row.pest)+'</span></li>').join('')+'</ul></details>').join('');
 }
 out.innerHTML=table+(r.html||'');out.hidden=!out.innerHTML;}
 q.addEventListener('input',()=>{clearTimeout(handle);handle=setTimeout(result,220);});
 document.querySelector('.cp-search').addEventListener('submit',result);
 AS.load().then(()=>{ready=true;result();}).catch(()=>{});
})();
</script>'''
active_body='<ul class="cp-grid pro-route-cards">'+''.join(active_links)+'</ul>'+directory('ابحث عن المادة الفعالة',active_cards)+'<section class="pro-db-results" id="pro-db-results" data-scope="actives" hidden></section>'+str(a.select_one('.calc-disclaimer'))
page('actives','المستحضرات والمواد الفعالة','من المادة الفعالة للاسم التجاري','اكتب اسم المادة الفعالة بالعربي أو بالإنجليزي وشوف الأسماء التجارية المتداولة في مصر من جداول الموقع.',active_body,filter_js+lookup_script,search_form=local_search('اسم المادة الفعالة بالعربي أو بالإنجليزي','pro-results'))

lib=BeautifulSoup(read('library.html'),'html.parser'); lib_cards=[]
extra={}
for row in data('pesticides'):
    extra.setdefault('pdf/'+row['file'],[]).extend([row.get('crop',''),row.get('disease',''),*(row.get('actives') or [])])
section_cards=[]
for i,x in enumerate(lib.select('a.dis-cta')):
    section_cards.append(card(x.b.get_text(' ',strip=True),'', ['images/home/sec-amrad.webp','images/heroes-sec/products.webp'][i],href=x['href']))
main_disease=lib.select_one('a[href="library-diseases.html"]'); assert main_disease
section_cards.append(card('مكتبة الأمراض الكبيرة','الصور والمصادر','images/heroes-sec/library.webp',href=main_disease['href']))
for i,box in enumerate(lib.select('.lib-card')):
    h=box.select_one('h3'); links=box.select('a[href]'); assert links, (i,box.get('id'))
    top=box.select_one('a.card-open') or links[0]; img=box.select_one('img[src]'); desc=box.select_one('p'); n=box.select_one('.lib-top .count'); cat=box.select_one('.tag'); card_id=box.get('id'); title=h.get_text(' ',strip=True) if h else parse_qs(urlparse(box.select_one('a.wa')['href']).query)['text'][0].splitlines()[0]
    url=top['href']; cover=img['src'] if img and P(img['src'].split('?')[0]).is_file() else 'images/heroes-sec/library.webp'
    label=' · '.join(el.get_text(' ',strip=True) for el in (cat,n) if el)
    alt=card(title,label,cover,href=url,desc=desc.get_text(' ',strip=True) if desc else None)
    # Preserve alternate view, download and share targets and filenames from the library.
    actions=''.join(f'<a href="{e(a["href"])}"'+(' download="'+e(a['download'])+'"' if a.has_attr('download') else '')+(' target="_blank" rel="noopener"' if a.get('target')=='_blank' else '')+f'>{e(a.get_text(" ",strip=True))}</a>' for a in links if a is not top and a.get_text(' ',strip=True))
    if actions:alt=alt.replace('</a></li>','</a><div class="pro-lib-actions">'+actions+'</div></li>')
    search_text=' '.join([title,label,desc.get_text(' ',strip=True) if desc else '',*extra.get(url,[])])
    alt=alt.replace('<li>',f'<li data-search="{e(search_text)}"'+(f' id="{e(card_id)}"' if card_id else '')+'>',1)
    if top.get('target')=='_blank':alt=alt.replace('class="cp-card"', 'class="cp-card" target="_blank" rel="noopener"',1)
    if i>=8:alt=alt.replace('height="200"','height="200" loading="lazy"',1)
    lib_cards.append(alt)
lib_shortcuts=''.join(f'<a class="pro-secondary" href="{k}">{v}</a>' for k,v in [('articles.html','المقالات'),('books.html','الكتب والملفات'),('library.html#lib-pests','فهرس الأمراض والآفات'),('rodents.html','القوارض الزراعية')])
lib_body='<ul class="cp-grid pro-route-cards">'+''.join(section_cards)+'</ul><div class="pro-lib-shortcuts">'+lib_shortcuts+'</div>'+directory('الأدلة والكتب',lib_cards)+'<section class="pro-db-results" id="pro-db-results" data-scope="library" hidden></section>'+str(lib.select_one('.lib-note'))
page('library','المكتبة','أدلة ومقالات وكتب','كل كتيّب ومقال عن المحاصيل والأمراض، جاهز للعرض والتحميل.',lib_body,filter_js+lookup_script,search_form=local_search('دوّر على كتاب أو دليل أو محصول','pro-results'))
