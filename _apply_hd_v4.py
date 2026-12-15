# -*- coding: utf-8 -*-
"""يوحّد هيدر كل صفحات الموقع على نسخة الرئيسية (hd-v3) + body.hd-legacy + ملفات الستايل/الجافاسكربت."""
import io,re,sys,glob,os

src=io.open('_hd_src.txt',encoding='utf-8').read() if os.path.exists('_hd_src.txt') else io.open('index.html',encoding='utf-8').read()
i=src.find('<header class="hd hd-v3">'); j=src.find('</header>',i)
TPL=src[i:j+9]
TPL_NOMARK=TPL.replace('<a class="on" href="index.html">الرئيسية</a>','<a href="index.html">الرئيسية</a>')
LBL={'index.html':'الرئيسية','crops.html':'المحاصيل','amrad.html':'الأمراض','deficiency.html':'نقص العناصر','actives.html':'المستحضرات','weeds.html':'الحشائش','articles.html':'المكتبة','about.html':'عن أجروتك'}
SKIP=('preview-','index-v2','voicetest','prev-','prev.')

def build(onhref):
    h=TPL_NOMARK
    if onhref in LBL:
        old='<a href="%s">%s'%(onhref,LBL[onhref])
        if old in h:
            h=h.replace(old,'<a class="on" href="%s">%s'%(onhref,LBL[onhref]),1)
    return h

def guess(f):
    b=os.path.basename(f)
    if b.startswith(('crop-','crops-')): return 'crops.html'
    if b.startswith(('disease-','diseases','amrad')): return 'amrad.html'
    for k in ('deficiency','actives','weeds','weed-','articles','article','about','group','gallery','guide','photos','shop','spray'):
        if b.startswith(k):
            return {'weed-':'weeds.html','articles':'articles.html','article':'articles.html','group':'amrad.html','gallery':'articles.html','guide':'articles.html','photos':'articles.html','shop':'actives.html','spray':'actives.html'}.get(k,'index.html')
    return 'index.html'

def patch(f):
    s=io.open(f,encoding='utf-8').read()
    if 'hd-v3' in s: return 'already'
    # الصفحات اللي مبنية على ref-shell.css ليها هيدرها الخاص — منلمسهاش
    if os.path.basename(f) == 'crops.html' and 'ref-shell.css' in s: return 'skip-own-header'
    m=re.search(r'<header\b[^>]*class="[^"]*hd[^"]*"[^>]*>.*?</header>',s,re.S)
    if not m:
        m=re.search(r'<header\b[^>]*>.*?</header>',s,re.S)
    if not m: return 'noheader'
    old=m.group(0)
    on=re.search(r'<a class="on" href="([^"]+)"',old)
    onhref=on.group(1) if on else guess(f)
    if onhref not in LBL: onhref=guess(f)
    s=s[:m.start()]+build(onhref)+s[m.end():]
    if 'home-header-v3.css' not in s:
        s=s.replace('</head>','<link rel="stylesheet" href="home-header-v3.css?v=3">\n</head>',1)
    for js in ('js/hd-wx.js','js/hd-day.js'):
        if js not in s:
            s=s.replace('</body>','<script src="%s?v=3" defer></script>\n</body>'%js,1)
    # body class
    if 'hd-legacy' not in s:
        mb=re.search(r'<body([^>]*)>',s)
        if mb:
            attrs=mb.group(1)
            mc=re.search(r'class="([^"]*)"',attrs)
            if mc:
                newc=mc.group(1)+' hd-legacy'
                s=s[:mb.start()]+'<body'+attrs.replace(mc.group(0),'class="%s"'%newc,1)+'>'+s[mb.end():]
            else:
                s=s[:mb.start()]+'<body class="hd-legacy"'+attrs+'>'+s[mb.end():]
    io.open(f,'w',encoding='utf-8').write(s)
    return 'ok'

if __name__=='__main__':
    files=[]
    for pat in sys.argv[1:]: files+=sorted(glob.glob(pat))
    res={}
    for f in files:
        b=os.path.basename(f)
        if b.startswith(SKIP) or b in ('index.html','about.html','sections.html','amrad.html','library.html'):
            res['skipped']=res.get('skipped',0)+1; continue
        r=patch(f); res[r]=res.get(r,0)+1
    print(res,'total',len(files))
