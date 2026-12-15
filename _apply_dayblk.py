# -*- coding: utf-8 -*-
"""يضيف بلوك «مرض النهارده» تحت الهيدر (بره .shell-top) في كل صفحة فيها هيدر v3."""
import io,re,glob,os
src=io.open('_hd_src.txt',encoding='utf-8').read() if os.path.exists('_hd_src.txt') else io.open('index.html',encoding='utf-8').read()
i=src.find('<details class="hd-dayblk"'); j=src.find('</details>',i)
BLK=src[i:j+10]
SKIP=('preview-','index-v2','voicetest','prev-','prev.')

def after_shelltop(s):
    k=s.find('<div class="shell-top">')
    if k<0: return None
    depth=0; pos=k
    for m in re.finditer(r'<div\b|</div>',s[k:]):
        tok=m.group(0)
        if tok=='</div>':
            depth-=1
            if depth==0:
                return k+m.end()
        else:
            depth+=1
    return None

res={}
for f in sorted(glob.glob('*.html')):
    b=os.path.basename(f)
    if b.startswith(SKIP) or b in ('index.html','amrad.html','library.html'): res['skip']=res.get('skip',0)+1; continue
    s=io.open(f,encoding='utf-8').read()
    if 'hd-v3' not in s: res['no-v3']=res.get('no-v3',0)+1; continue
    if 'hd-dayblk' in s: res['already']=res.get('already',0)+1; continue
    p=after_shelltop(s)
    if p is None:
        m=re.search(r'</header>',s)
        if not m: res['noheader']=res.get('noheader',0)+1; continue
        p=m.end()
    s=s[:p]+'\n'+BLK+s[p:]
    io.open(f,'w',encoding='utf-8').write(s)
    res['ok']=res.get('ok',0)+1
print(res)
