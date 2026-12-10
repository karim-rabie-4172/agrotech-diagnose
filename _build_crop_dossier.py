# -*- coding: utf-8 -*-
"""يبني data/crop-dossier.json من بيانات الموقع نفسها (بدون أي إضافة)."""
import json,re,unicodedata

def norm(s):
    s=(s or '').strip()
    s=re.sub(r'[\u064B-\u0652\u0670\u0640]','',s)
    s=re.sub(r'[\u0623\u0625\u0622\u0671]','\u0627',s)
    s=s.replace('\u0649','\u064A').replace('\u0629','\u0647').replace('\u0624','\u0648').replace('\u0626','\u064A')
    return re.sub(r'\s+',' ',s).lower()

prods=json.load(open('data/products.json',encoding='utf-8'))
AR={}
for pr in prods.get('products',[]):
    a=(pr.get('active') or '').strip()
    if a and pr.get('active_ar') and a not in AR: AR[a]=pr['active_ar']
crops=json.load(open('data/crops.json',encoding='utf-8'))
lib=json.load(open('data/library.json',encoding='utf-8'))
cw=json.load(open('data/crop-weeds.json',encoding='utf-8'))
dimg=json.load(open('data/disease-images.json',encoding='utf-8'))
didx=json.load(open('data/diseases-index.json',encoding='utf-8'))
nuts=json.load(open('data/nutrients.json',encoding='utf-8'))
try: nimg=json.load(open('data/nutrient-images.json',encoding='utf-8'))
except Exception: nimg={}

# index الصور: اسم المرض -> صورة
img_by_name={}
for r in dimg:
    for nm in [r.get('disease')]+ (r.get('aliases') or []):
        if not nm: continue
        k=norm(nm)
        if k and k not in img_by_name and r.get('img'): img_by_name[k]=r['img']
def find_img(name,crop=None):
    n=norm(name)
    if n in img_by_name: return img_by_name[n]
    best=None
    for k,v in img_by_name.items():
        if len(k)<4: continue
        if k in n or n in k:
            if best is None or len(k)>len(best[0]): best=(k,v)
    return best[1] if best else ''

# index الأنواع من فهرس الأمراض: (crop,item)->kind
kind_by={}
for c in didx.get('crops',[]):
    for it in c.get('items',[]):
        kind_by[(norm(c.get('name')),norm(it.get('name')))]=it.get('kind','')
def find_kind(crop,item):
    k=kind_by.get((norm(crop),norm(item)))
    if k: return k
    n=norm(item)
    for (cn,inn),v in kind_by.items():
        if cn==norm(crop) and (inn in n or n in inn) and v: return v
    return ''

FUNGAL=('عفن','اعفان','بياض','صدأ','لفحه','لفحة','تبقع','انثراكنوز','جرب','تفحم','لطعه','ندوه','ندوة','ذبول','تصمغ','ابيضاض','تقرح','سخونه','سخونة','بوتريتس','فيوزاريوم','ريزوكتونيا','سكليروشيا','بيثيوم','موت البادرات')
INSECT=('دوده','دودة','ديدان','حشره','حشرة','حشرات','ذبابه','ذبابة','من ','منّ','توتا','ثاقبه','ثاقبة','حفار','خنفساء','نطاط','بق ','جاسيد','تربس','ذبول','صانعات','انفاق','فراشه','فراشة','عثه','عثة','جراد','نمل','قراد','بق')
MITE=('اكاروس','حلم','عنكبوت')
NEMA=('نيماتودا','نيماتودى','نيماتودي')
def section_of(crop,pest):
    k=norm(find_kind(crop,pest) or '')
    n=norm(pest)
    if 'نيماتود' in k or any(w in n for w in NEMA): return 'nematode'
    if 'اكاروس' in k or any(w in n for w in MITE): return 'mites'
    if 'فطر' in k or 'بكتير' in k or 'فيروس' in k: return 'fungal'
    if 'حشر' in k: return 'insects'
    if any(w in n for w in FUNGAL): return 'fungal'
    if any(w in n for w in INSECT): return 'insects'
    if any(w in n for w in MITE): return 'mites'
    return 'insects'

# crop label -> key
label_key={}
for c in crops:
    label_key[norm(c['name'])]=c['key']
def key_of_label(lbl):
    n=norm(lbl)
    if n in label_key: return label_key[n]
    if n.startswith(norm('حشائش ')):
        return label_key.get(n[len(norm('حشائش ')):].strip())
    for cn,k in label_key.items():
        if n.startswith(cn+' ') or cn.startswith(n+' '):
            return k
    return None

rows_by_key={}
for r in lib:
    k=key_of_label(r.get('crop',''))
    if not k: continue
    rows_by_key.setdefault(k,[]).append(r)

out={}
for c in crops:
    k=c['key']; nm=c['name']
    entry={'key':k,'name':nm,'sections':{}}
    weeds_rows=[r for r in rows_by_key.get(k,[]) if norm(r.get('crop','')).startswith(norm('حشائش'))]
    pest_rows=[r for r in rows_by_key.get(k,[]) if not norm(r.get('crop','')).startswith(norm('حشائش'))]
    # الحشائش
    w=cw.get(k)
    weeds=[]
    if w:
        for g in w.get('groups',[]):
            for cat in g.get('cats',[]):
                prods=[{'trade':x.get('trade',''),'active':x.get('active',''),'ar':AR.get((x.get('active') or '').strip(),''),'rate':x.get('rate',''),'phi':'','page':x.get('page','')} for x in cat.get('rows',[])]
                lbl=cat.get('cat','')
                wimg=''
                for s2 in w.get('species',[]):
                    a=norm(s2.get('ar',''))
                    if len(a)>3 and a in norm(lbl) and s2.get('img'): wimg=s2['img']; break
                weeds.append({'name':lbl,'table':g.get('table',''),'img':wimg,'products':prods})
        for s in w.get('species',[]):
            weeds.append({'name':s.get('ar',''),'table':'أنواع الحشائش','img':s.get('img',''),'latin':s.get('latin',''),'products':[]})
    # المبيدات مجمعة بالآفة
    grouped={}
    for r in pest_rows:
        p=r.get('pest','') or 'غير مذكورة'
        grouped.setdefault(p,[]).append(r)
    for p,rows in grouped.items():
        sec=section_of(nm,p)
        item={'name':p,'img':find_img(p,nm),'products':[{'trade':x.get('trade',''),'active':x.get('active',''),'ar':AR.get((x.get('active') or '').strip(),''),'rate':x.get('rate',''),'phi':x.get('phi'),'file':x.get('file',''),'page':x.get('page','')} for x in rows]}
        entry['sections'].setdefault(sec,[]).append(item)
    if weeds: entry['sections']['weeds']=weeds
    # نقص العناصر
    nn=[]
    for el in nuts:
        if any(norm(nm) in norm(cr) or norm(cr) in norm(nm) for cr in el.get('crops',[])):
            img=''
            for it in (nimg.get('items') or []):
                if norm(it.get('name',''))==norm(el.get('name','')) and it.get('img'):
                    img=it['img']; break
            nn.append({'name':el.get('name',''),'img':img,'products':[]})
    if nn: entry['sections']['nutrients']=nn
    if entry['sections']: out[k]=entry

json.dump(out,open('data/crop-dossier.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
tot=sum(len(v['sections']) for v in out.values())
print('crops with dossier:',len(out))
m=out.get('maize',{})
print('maize sections:',{k:len(v) for k,v in m.get('sections',{}).items()})
for sec,items in list(m.get('sections',{}).items())[:6]:
    print(' ',sec,[ (i['name'][:28], len(i['products']), bool(i.get('img'))) for i in items[:3]])
