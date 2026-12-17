# -*- coding: utf-8 -*-
import csv, io, json, os, re, unicodedata
ROOT='/downloads/hv2'
rows=list(csv.DictReader(io.open('/downloads/cards280-6ff93e2e.csv',encoding='utf-8-sig')))
idx=json.load(io.open(os.path.join(ROOT,'data/amrad/index.json'),encoding='utf-8'))
ar2key={c['ar']:c['key'] for c in idx['crops']}
def toks(s):
    s=unicodedata.normalize('NFKC',s or '')
    s=re.sub(r'[\(\)\[\]،,\.]',' ',s)
    for a,b in (('أ','ا'),('إ','ا'),('آ','ا'),('ة','ه'),('ى','ي')):
        s=s.replace(a,b)
    return set(w for w in re.sub(r'[^\w\u0600-\u06FF ]',' ',s).split() if len(w)>2 and w not in ('في','من','على','مع','او'))
cards={}
for c in idx['crops']:
    p=os.path.join(ROOT,'data/amrad/%s.json'%c['key'])
    if not os.path.exists(p): continue
    for k in json.load(io.open(p,encoding='utf-8')):
        cards.setdefault(c['key'],[]).append((k['name'],len(k.get('images') or []),toks(k['name'])))
# try token-overlap matching
two=[];one=[];miss=[]
for r in rows:
    key=ar2key.get(r['crop'].strip(),r['crop'].strip())
    t=toks(r['card_title'])
    best=None;bs=0
    for n,i,ct in cards.get(key,[]):
        if not t or not ct: continue
        sc=len(t&ct)/max(1,min(len(t),len(ct)))
        if sc>bs: bs=sc;best=(n,i)
    if best and bs>=0.75:
        (two if best[1]>=2 else one).append((r,best[0],best[1],round(bs,2)))
    else:
        miss.append((r, best[0] if best else '', round(bs,2)))
print('token-match: 2+',len(two),'| <2',len(one),'| unmatched',len(miss))
for m in miss[:6]: print('  MISS',m[0]['crop'],'|',m[0]['card_title'],'| closest:',m[1],m[2])
with io.open('/downloads/cards280-remaining.csv','w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(['card_id','crop','card_title','page_path','closest_card_on_site','images_now','match_score'])
    for r,nm,i,sc in sorted(one,key=lambda x:(x[0]['crop'],x[0]['card_title'])): w.writerow([r['card_id'],r['crop'],r['card_title'],r.get('page_path',''),nm,i,sc])
    for r,nm,sc in miss: w.writerow([r['card_id'],r['crop'],r['card_title'],r.get('page_path',''),nm,'?',sc])
with io.open('/downloads/cards280-done.csv','w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(['card_id','crop','card_title','page_path','card_name_on_site','images_now'])
    for r,nm,i,sc in sorted(two,key=lambda x:(x[0]['crop'],x[0]['card_title'])): w.writerow([r['card_id'],r['crop'],r['card_title'],r.get('page_path',''),nm,i])
print('written remaining/done CSVs')
