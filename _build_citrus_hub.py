# -*- coding: utf-8 -*-
import json,re,html
lib=json.load(open('data/library.json',encoding='utf-8'))
orange=[r for r in lib if r.get('crop')=='الموالح (البرتقال)']
def esc(s): return html.escape(s or '')

SUBS=[
 ('orange','البرتقال','images/gallery/orange-b212.webp','pdf/pest-orange-2.pdf','اجرو-تيك-البرتقال.pdf'),
]
def card(cid,name,img,pdf,dl,count,desc):
    ph=('<img class="cit-img" src="%s" alt="%s" loading="lazy" decoding="async">'%(img,esc(name)) if img
        else '<div class="cit-img cit-img-none">صورة غير متوفرة</div>')
    if pdf:
        btns=('<div class="cit-acts"><a class="cit-b" href="%s" target="_blank" rel="noopener">عرض PDF</a>'
              '<a class="cit-b cit-dl" href="%s" download="%s">تحميل PDF</a></div>'%(pdf,pdf,dl))
    else:
        btns=('<div class="cit-acts"><span class="cit-b cit-off">ملف المحصول غير متوفر</span>'
              '<a class="cit-b cit-dl" href="pdf/citrus-guide-8.pdf" target="_blank" rel="noopener">دليل الموالح العام</a></div>')
    return ('<article class="cit-card" id="%s">%s<h3>%s</h3><p>%s</p>'
            '<p class="cit-meta">%s</p>%s</article>'%(cid,ph,esc(name),esc(desc),esc(count),btns))

descs={
 'orange':'آفات البرتقال المسجلة في جداول المكتبة (عفن السرة) والمستحضرات بالمعدل وفترة الأمان.',
 'lemon':'لسه مفيش جدول مستحضرات مخصص لليمون في بيانات الموقع — أول ما يتضاف هيظهر هنا.',
 'mandarin':'لسه مفيش جدول مستحضرات مخصص لليوسفي في بيانات الموقع — أول ما يتضاف هيظهر هنا.',
 'narang':'لسه مفيش جدول مستحضرات مخصص للنارنج في بيانات الموقع — أول ما يتضاف هيظهر هنا.',
}
counts={'orange':'%d مستحضر مسجّل'%len(orange),'lemon':'مش مذكورة في الجداول','mandarin':'مش مذكورة في الجداول','narang':'مش مذكورة في الجداول'}

cards=''.join(card(cid,nm,img,pdf,dl,counts[cid],descs[cid]) for cid,nm,img,pdf,dl in SUBS)

# تفاصيل البرتقال
rows=''.join('<tr><td>%s</td><td class="act">%s</td><td>%s</td></tr>'%(esc(r['trade']),esc(r['active']),esc(r.get('rate',''))) for r in orange)
orange_detail=('<div class="cit-detail" id="orange-detail"><h3>البرتقال — عفن السرة</h3>'
  '<p class="cit-note">%d مستحضر مسجّل على عفن السرة في البرتقال، زي ما هي في جداول المكتبة.</p>'
  '<table class="cit-tbl"><thead><tr><th>الاسم التجاري</th><th>المادة الفعالة</th><th>المعدل</th></tr></thead><tbody>%s</tbody></table></div>')%(len(orange),rows)

css='''<style id="cit-hub-css">
#cit-hub{padding:18px 0 6px}
#cit-hub h2{font-size:19px;font-weight:900;color:#0b2e22;margin:0 0 10px}
.cit-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:10px}
.cit-card{background:#f7f5ee;border:1px solid #e0dbcb;border-radius:16px;padding:10px;display:flex;flex-direction:column;gap:6px}
.cit-img{width:100%;height:96px;object-fit:cover;border-radius:12px;display:block;background:#e9e4d6}
.cit-img-none{display:flex;align-items:center;justify-content:center;font-size:12px;font-weight:800;color:#8a8f7f}
.cit-card h3{margin:2px 0 0;font-size:15px;font-weight:900;color:#0b2e22}
.cit-card p{margin:0;font-size:12.5px;line-height:1.7;color:#4a6156}
.cit-meta{font-weight:800;color:#8a6413!important;font-size:11.5px!important}
.cit-acts{display:flex;flex-wrap:wrap;gap:6px;margin-top:2px}
.cit-b{background:#0b2e22;color:#fff;border-radius:999px;padding:7px 12px;font-size:12px;font-weight:800;text-decoration:none;display:inline-block}
.cit-b.cit-dl{background:#c9a227;color:#0b2e22}
.cit-b.cit-off{background:#efece2;color:#5b6b62;border:1px solid #e0dbcb}
.cit-detail{margin:14px 0 0;background:#fff;border:1px solid #e0dbcb;border-radius:16px;padding:12px}
.cit-detail h3{margin:0 0 6px;font-size:16px;color:#0b2e22}
.cit-note{margin:0 0 8px;font-size:12.5px;color:#4a6156}
.cit-tbl{width:100%;border-collapse:collapse;font-size:12.5px}
.cit-tbl th,.cit-tbl td{border-bottom:1px solid #ece7d8;padding:7px 6px;text-align:right;vertical-align:top}
.cit-tbl th{background:#f7f5ee;font-weight:900;color:#0b2e22}
.cit-tbl td.act{color:#1f7a4d;font-weight:900}
@media(max-width:360px){.cit-grid{grid-template-columns:1fr}}
</style>'''

block=('<section id="cit-hub"><div class="wrap">%s<h2>محاصيل الموالح</h2><div class="cit-grid">%s</div>%s</div></section>'
       %(css,cards,orange_detail))

p='crop-citrus.html'; s=open(p,encoding='utf-8').read()
s=re.sub(r'<section id="cit-hub">.*?</section>','',s,flags=re.S)
i=s.find('</div></div><section><div class="wrap"><p style="margin:16px 0 0">')
assert i>0
j=i+len('</div></div>')
s=s[:j]+block+s[j:]
open(p,'w',encoding='utf-8').write(s)
print('citrus hub inserted, orange rows',len(orange))
