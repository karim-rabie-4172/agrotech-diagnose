# -*- coding: utf-8 -*-
"""يبني بطاقة رش HTML لكل محصول من data/spray-program.json، وبعدها تتحول PDF بـ Chrome."""
import json, os, re, html, subprocess, sys
sp=json.load(open('data/spray-program.json',encoding='utf-8'))
crops=json.load(open('data/crops.json',encoding='utf-8'))
key={c['name']:c['key'] for c in crops}
key['الذرة الشامية']='maize'
os.makedirs('_build/cards',exist_ok=True)
meta=sp['meta']
tmpl=open('_build/cards/template.html',encoding='utf-8').read()

def esc(s): return html.escape(str(s or ''))

made=[]
for c in sp['crops']:
    name=c['crop_ar']; k=key.get(name) or 'crop%d'%len(made)
    parts=[]
    for pest in c['pests']:
        rows=''
        for p in pest['products']:
            rows+=('<tr><td><b>%s</b></td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (
                esc(p.get('trade_name')), esc(p.get('active_ingredient')), esc(p.get('concentration_formulation')),
                esc(p.get('rate')), (str(p.get('phi_days'))+' يوم') if p.get('phi_days') is not None else '—'))
        parts.append('<div class="pest"><h2>%s</h2><div class="time">%s <span style="color:#8a978c">(ص %s)</span></div>'
                     '<table><thead><tr><th>الاسم التجاري</th><th>المادة الفعالة</th><th>التركيز/التحضير</th><th>المعدل</th><th>فترة الأمان</th></tr></thead><tbody>%s</tbody></table></div>'
                     % (esc(pest['pest_ar']), esc(pest.get('timing')), esc(pest.get('timing_page')), rows))
    doc=tmpl.format(crop=esc(name), source=esc(meta.get('source')), year=esc(meta.get('edition_year')),
                    pages=esc(c.get('book_pages')), body='\n'.join(parts), npests=len(c['pests']),
                    nprod=sum(len(p['products']) for p in c['pests']))
    hp=f'_build/cards/card-{k}.html'
    open(hp,'w',encoding='utf-8').write(doc)
    out=f'pdf/spray-card-{k}.pdf'
    subprocess.run(['google-chrome','--headless=new','--no-sandbox','--disable-gpu','--no-pdf-header-footer',
                    f'--print-to-pdf={os.path.abspath(out)}', 'file://'+os.path.abspath(hp)],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    made.append({'key':k,'name':name,'pdf':out,'pages':c.get('book_pages'),
                 'npests':len(c['pests']),'nprod':sum(len(p['products']) for p in c['pests'])})
    print(k, name, out, os.path.getsize(out))
json.dump(made, open('_build/cards/index.json','w',encoding='utf-8'), ensure_ascii=False, indent=1)
