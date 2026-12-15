# -*- coding: utf-8 -*-
"""حوّل هيدر الصفحات من النسخة القديمة (.hd) للنسخة الجديدة (.hd hd-v3) زي الرئيسية."""
import io,re,sys,glob

src=io.open('index.html',encoding='utf-8').read()
i=src.find('<header class="hd hd-v3">'); j=src.find('</header>',i)
TPL=src[i:j+9]
# النسخة القالب من غير علامة "on" على أي لينك
TPL_NOMARK=TPL.replace('<a class="on" href="index.html">الرئيسية</a>','<a href="index.html">الرئيسية</a>')
assert TPL_NOMARK.count('class="on"')==0, 'unexpected .on in template'
LINKS=['index.html','crops.html','amrad.html','deficiency.html','actives.html','weeds.html','articles.html','about.html']
LBL={'index.html':'الرئيسية','crops.html':'المحاصيل','amrad.html':'الأمراض','deficiency.html':'نقص العناصر','actives.html':'المستحضرات','weeds.html':'الحشائش','articles.html':'المكتبة','about.html':'عن أجروتك'}
def build(onhref):
    h=TPL_NOMARK
    if onhref in LBL:
        old='<a href="%s">%s'%(onhref,LBL[onhref])
        if old in h:
            h=h.replace(old,'<a class="on" href="%s">%s'%(onhref,LBL[onhref]),1)
    return h

def patch(f):
    s=io.open(f,encoding='utf-8').read()
    if 'hd-v3' in s: return 'already'
    m=re.search(r'<header class="hd">.*?</header>',s,re.S)
    if not m: return 'noheader'
    old=m.group(0)
    on=re.search(r'<a class="on" href="([^"]+)"',old)
    onhref=on.group(1) if on else None
    if not onhref:
        # خمّن من اسم الصفحة
        for k in ('crops.html','amrad.html','deficiency.html','actives.html','weeds.html','articles.html','about.html'):
            if f.startswith(k.split('.')[0]): onhref=k; break
    s=s[:m.start()]+build(onhref)+s[m.end():]
    if 'home-header-v3.css' not in s:
        s=s.replace('</head>','<link rel="stylesheet" href="home-header-v3.css?v=3">\n</head>',1)
    for js in ('js/hd-wx.js','js/hd-day.js'):
        if js not in s:
            s=s.replace('</body>','<script src="%s?v=3" defer></script>\n</body>'%js,1)
    io.open(f,'w',encoding='utf-8').write(s)
    return 'ok'

if __name__=='__main__':
    files=[]
    for pat in sys.argv[1:]: files+=sorted(glob.glob(pat))
    res={}
    for f in files:
        r=patch(f); res[r]=res.get(r,0)+1
    print(res, 'total', len(files))
