import io,re,json,os

for f in ('index.html','ref-shell.css'):
    s=io.open(f,encoding='utf-8').read()
    if '.hero-txt{display:flex' not in s:
        s=s.replace('.hero-txt{background:','.hero-txt{display:flex;flex-direction:column;justify-content:center;background:',1)
        io.open(f,'w',encoding='utf-8').write(s)
        print('hero-txt centered in',f)

crops=json.load(io.open('data/crops.json'))
counts=json.load(io.open('data/crop-counts.json'))
SEASON = json.load(io.open('data/crop-season.json', encoding='utf-8'))
SEC={'veg':'خضروات','fruit':'فواكه','field':'محاصيل حقلية','herb':'أعشاب'}
CLS={'veg':'g','fruit':'o','field':'d','herb':'h'}

def guide_of(c):
    for cd in (c.get('cardData') or []):
        if cd.get('id')==c.get('guide'): return cd
    for cd in (c.get('cardData') or []):
        if cd.get('tag')=='دليل زراعة': return cd
    return None

cards=[]
for c in crops:
    k=c['key']; name=c['name']; sec=c['section']
    n=(counts.get(k) or {}).get('n',0)
    img='images/heroes/%s.jpg'%k
    has_img=os.path.exists(img)
    g=guide_of(c)
    href='crop-%s.html'%k if os.path.exists('crop-%s.html'%k) else 'amrad.html'
    desc=''
    if g and g.get('desc'):
        desc=g['desc'].strip()
        if len(desc)>105: desc=desc[:103].rstrip('،. ')+'…'
    rows=['<li><span class="mi"><svg viewBox="0 0 24 24"><path d="M4 6h16M4 12h16M4 18h10"/></svg></span><span>القسم: %s</span></li>'%SEC[sec]]
    if n>0:
        rows.append('<li><span class="mi"><svg viewBox="0 0 24 24"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 9h18"/></svg></span><span><b class="n">%d</b> بطاقة تشخيص</span></li>'%n)
    if g:
        rows.append('<li><span class="mi"><svg viewBox="0 0 24 24"><path d="M4 5h16v14H4z"/><path d="M8 9h8M8 13h5"/></svg></span><span>%s</span></li>'%g['title'])
    sd=SEASON.get(k)
    IC={'season':'<path d="M12 21V8"/><path d="M12 12c0-4 3-7 7-7 0 4-3 7-7 7Z"/><path d="M12 16c0-4-3-7-7-7 0 4 3 7 7 7Z"/>',
        'water':'<path d="M12 3c3 4 6 6.6 6 10a6 6 0 0 1-12 0c0-3.4 3-6 6-10Z"/>',
        'tips':'<path d="M12 3a6 6 0 0 0-3 11v3h6v-3a6 6 0 0 0-3-11Z"/><path d="M10 20h4"/>'}
    if sd:
        for fld,label in (('season','الموسم'),('water','الاحتياج المائي'),('tips','أهم النصائح')):
            v=sd.get(fld)
            if not v: continue
            if isinstance(v,list): v=' • '.join(v)
            rows.append('<li class="ds %s"><span class="mi"><svg viewBox="0 0 24 24">%s</svg></span><span><b>%s:</b> %s</span></li>'%(fld,IC[fld],label,v))
    elif desc:
        rows.append('<li class="ds"><span class="mi"><svg viewBox="0 0 24 24"><path d="M12 21c0-6 3-10 9-11 0 7-4 11-9 11Z"/><path d="M12 21C12 15 9 11 3 10c0 7 4 11 9 11Z"/></svg></span><span>%s</span></li>'%desc)
    top = ('<img src="%s" alt="%s">'%(img,name)) if has_img else '<span class="noimg"></span>'
    cards.append('''<article class="cc" data-sec="%s" data-name="%s %s">
  <div class="top">%s<span class="chip %s">%s</span></div>
  <h3>%s</h3>
  <ul class="meta">%s</ul>
  <a class="go" href="%s">عرض التفاصيل <svg viewBox="0 0 24 24"><path d="M19 12H5"/><path d="m11 6-6 6 6 6"/></svg></a>
</article>'''%(sec,name,k,top,CLS[sec],SEC[sec],name,''.join(rows),href))

CSS=io.open('_crops.css',encoding='utf-8').read()
shell=io.open('about-ref.html',encoding='utf-8').read()
head=shell[:shell.index('</head>')]
head=head.replace('<title>من نحن — اجرو تيك جروب | AgroTech Group</title>','<title>دليل المحاصيل — اجرو تيك جروب | AgroTech Group</title>')
head=re.sub(r'<meta name="description" content="[^"]*">','<meta name="description" content="دليل المحاصيل في اجرو تيك جروب: 68 محصولًا مصريًا، لكل محصول أمراضه وآفاته وأعشابه ونقص العناصر ودليل الزراعة — بقلم م. كريم ربيع.">',head)
head=head+'\n<style>'+CSS+'</style>\n'

h0=shell.index('<header class="hd">'); h1=shell.index('</header>')+len('</header>')
header=shell[h0:h1].replace('<a class="on" href="about.html">من نحن</a>','<a href="about.html">من نحن</a>').replace('<a href="crops.html">دليل المحاصيل</a>','<a class="on" href="crops.html">دليل المحاصيل</a>')
footer=shell[shell.index('<div class="tb tb-bot">'):]

body=io.open('_crops_body.html',encoding='utf-8').read()
body=body.replace('<!--CARDS-->','\n'.join(cards)).replace('<!--HEADER-->',header).replace('<!--FOOTER-->',footer)
JS=io.open('_crops.js',encoding='utf-8').read()
html=head+body.replace('</body>',JS+'</body>')
io.open('crops.html','w',encoding='utf-8').write(html)
print('crops.html written', len(cards),'cards')
