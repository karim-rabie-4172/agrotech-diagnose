#!/usr/bin/env python3
"""يستخرج جدول «العروات والمواعيد» من أدلة المحاصيل (PDF) إلى data/planting.json.
مفيش شهر مضاف من عندنا: الخانات بتتقرأ من الجدول زي ما هو، واللي مش بيتقرأ صح بيتسيب."""
import glob,subprocess,re,io,json,os
MONTHS=['يناير','فبراير','مارس','أبريل','ابريل','مايو','يونيو','يوليو','أغسطس','اغسطس','سبتمبر','أكتوبر','اكتوبر','نوفمبر','ديسمبر']
def clean(s):
    s=re.sub(r'[\u200e\u200f\u202a-\u202e\u2066-\u2069]','',s)
    return re.sub(r'\s+',' ',s).strip()
def has_month(s): return any(m in s for m in MONTHS)
crops={c['key']:c['name'] for c in json.load(io.open('data/crops.json',encoding='utf-8'))}
out={'note':'مواعيد العروات منقولة من جدول «العروات والمواعيد» في أدلة المحاصيل المنشورة في مكتبة الموقع. الخانات زي ما هي في الدليل، واللي ما اتقرأش صح مش مكتوب.','source':'pdf/*-guide-*.pdf','crops':[]}
for p in sorted(set(glob.glob('pdf/*-guide-*.pdf'))):
    key=os.path.basename(p).split('-guide-')[0]
    t=subprocess.run(['pdftotext',p,'-'],capture_output=True,text=True).stdout
    i=t.find('العروات والمواعيد')
    if i<0: continue
    cells=[clean(x) for x in t[i:i+1500].split('\n') if clean(x)]
    # skip title + 4 header cells
    try:
        j=cells.index('مالحظة')
    except ValueError:
        j=4
    cells=cells[j+1:]
    rows=[]
    k=0
    while k+3<len(cells):
        name,plant,harvest,note=cells[k:k+4]
        if has_month(plant) and has_month(harvest) and not has_month(name) and len(name)<40:
            rows.append({'awra':name,'plant':plant,'harvest':harvest,'note':note})
            k+=4
        else:
            break
    if rows:
        out['crops'].append({'key':key,'name':crops.get(key,key),'pdf':p,'rows':rows})
io.open('data/planting.json','w',encoding='utf-8').write(json.dumps(out,ensure_ascii=False,indent=1))
print('crops with planting table:',len(out['crops']),'rows:',sum(len(c['rows']) for c in out['crops']))
for c in out['crops'][:6]:
    print(' -',c['name'],[ (r['awra'],r['plant'],r['harvest']) for r in c['rows']])
