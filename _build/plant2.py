import re,glob,os,json
MON=['يناير','فبراير','مارس','أبريل','ابريل','مايو','يونيو','يوليو','أغسطس','سبتمبر','أكتوبر','نوفمبر','ديسمبر']
M=r'(?:'+'|'.join(MON)+r')'
RANGE=re.compile(M+r'(?:\s*[–\-−]\s*'+M+r')?')
HDR=re.compile(r'العروة\s+(الزراعة|المشتل)')
crops={c['key']:c['name'] for c in json.load(open('data/crops.json',encoding='utf-8'))}
out={}
for f in sorted(glob.glob('_build/guide-text/*.txt')):
    base=os.path.basename(f).replace('-guide-','|')
    slug=base.split('|')[0]
    key=next((k for k in crops if k==slug or slug.startswith(k)),None)
    if not key: continue
    lines=open(f,encoding='utf-8').read().split('\n')
    idx=[i for i,l in enumerate(lines) if HDR.search(l)]
    if not idx: continue
    i=idx[0]; hdr=lines[i]
    variant='nursery' if 'المشتل' in hdr else 'planting'
    rows=[]
    for l in lines[i+1:i+9]:
        l=l.strip()
        if not l or not RANGE.search(l): break
        label=l.split()[0]
        ranges=[m.group(0).replace('−','–').replace('-','–') for m in RANGE.finditer(l)]
        rest=RANGE.sub(' ',l)
        rest=' '.join(rest.split())
        note=rest.replace(label,'',1).strip(' –—')
        note=note.replace('مالحظة','ملاحظة')
        row={'label':label}
        if variant=='nursery':
            row['nursery']=ranges[0] if ranges else '—'
            row['transplant']=ranges[1] if len(ranges)>1 else '—'
            row['harvest']=ranges[2] if len(ranges)>2 else '—'
        else:
            row['planting']=ranges[0] if ranges else '—'
            row['harvest']=ranges[1] if len(ranges)>1 else '—'
        row['note']=note if note else '—'
        rows.append(row)
    if rows:
        out[key]={'name':crops[key],'source':'pdf/'+os.path.basename(f).replace('.txt','.pdf'),'columns':variant,'seasons':rows}
json.dump(out,open('data/planting.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print(len(out),'crops,',sum(len(v['seasons']) for v in out.values()),'rows')
for k,v in list(out.items()):
    print('##',v['name'],v['columns'])
    for r in v['seasons']: print('   ',json.dumps(r,ensure_ascii=False))
