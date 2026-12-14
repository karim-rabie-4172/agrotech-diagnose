import os,io,sys,time
from PIL import Image
ROOT='/tmp/agro'; STATE='/tmp/comp2.txt'; MAXW=1000
deadline=time.time()+float(sys.argv[1] if len(sys.argv)>1 else 95)
done=set(io.open(STATE,encoding='utf-8').read().split()) if os.path.exists(STATE) else set()
files=[]
for dp,_,fs in os.walk(os.path.join(ROOT,'images')):
    for f in fs:
        if f.lower().endswith(('.jpg','.jpeg','.png','.webp')):
            p=os.path.join(dp,f)
            if p not in done: files.append(p)
files.sort(key=lambda p:-os.path.getsize(p))
st=io.open(STATE,'a',encoding='utf-8'); n=0; before=after=0
for p in files:
    if time.time()>deadline: break
    try:
        sz=os.path.getsize(p); im=Image.open(p); w,h=im.size
        if w>MAXW:
            im=im.resize((MAXW,int(h*MAXW/w)),Image.LANCZOS)
        ext=os.path.splitext(p)[1].lower()
        if ext in ('.jpg','.jpeg'):
            im.convert('RGB').save(p,'JPEG',quality=78,optimize=True,progressive=True)
        elif ext=='.png':
            if im.mode not in ('RGBA','LA','P'): im=im.convert('RGB')
            im.save(p,'PNG',optimize=True)
        else:
            im.save(p,'WEBP',quality=78,method=4)
        before+=sz; after+=os.path.getsize(p); n+=1
    except Exception as e:
        print('ERR',p,e)
    st.write(p+'\n')
st.close()
print('processed',n,'before MB',round(before/1e6,1),'after MB',round(after/1e6,1),'remaining',len(files)-n)
