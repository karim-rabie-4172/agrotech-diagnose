#!/usr/bin/env python3
"""يبني sitemap.html: خريطة موقع HTML ثابتة فيها لينك لكل صفحة.
الهدف: كل صفحة يبقى لها مسار زحف ثابت من لينك <a> عادي، مش من جافاسكربت."""
import io,glob,re,os,html
NOINDEX={'stats.html','voicetest.html','sitemap.html'}
def title_of(f):
    t=io.open(f,encoding='utf-8',errors='ignore').read()
    m=re.search(r'<title>(.*?)</title>',t,re.S)
    if not m: return f.replace('.html','').replace('-',' ')
    x=html.unescape(re.sub(r'\s+',' ',m.group(1))).strip()
    x=re.split(r'\s*[—|]\s*(?:اجرو تيك|أجرو تيك|AgroTech)',x)[0].strip()
    return x or f
pages=[f for f in glob.glob('*.html') if not f.startswith('_') and f not in NOINDEX]
pages=[f for f in pages if '</html>' in io.open(f,encoding='utf-8',errors='ignore').read().lower()]
pages += [f for f in glob.glob('en/*.html') if '</html>' in io.open(f,encoding='utf-8',errors='ignore').read().lower()]
groups=[('المحاصيل',lambda f:f.startswith('crop-')),
        ('الأمراض',lambda f:f.startswith('disease-')),
        ('الآفات',lambda f:f.startswith('pest-')),
        ('الحشائش',lambda f:f.startswith('weed-')),
        ('المقالات',lambda f:f.startswith('article-')),
        ('المعارض والصور',lambda f:f.startswith('gallery-') or f.startswith('photos-')),
        ('English pages',lambda f:f.startswith('en/')),
        ('أدلة PDF',lambda f:False)]
used=set()
secs=[]
for name,pred in groups:
    items=sorted([f for f in pages if pred(f)])
    if not items: continue
    used.update(items)
    secs.append((name,items))
rest=sorted([f for f in pages if f not in used])
secs.append(('صفحات الموقع',rest))
order=['index.html']
def link(f):
    return '<a href="%s">%s</a>'%(f,html.escape(title_of(f)))
parts=[]
for name,items in secs:
    if name=='صفحات الموقع':
        items=[f for f in items if f!='index.html']
        items=['index.html']+items if 'index.html' in pages else items
    parts.append('<section><h2>%s <span class="n">%d</span></h2><ul>%s</ul></section>'%(name,len(items),''.join('<li>%s</li>'%link(f) for f in items)))
total=len(pages)
doc='''<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>خريطة الموقع — كل صفحات اجرو تيك جروب</title>
<meta name="description" content="خريطة موقع اجرو تيك جروب: لينك لكل صفحة — المحاصيل، الأمراض، الآفات، الحشائش، المقالات، والمعارض.">
<meta name="robots" content="index,follow">
<link rel="canonical" href="https://karim-rabie-4172.github.io/agrotech-diagnose/sitemap.html">
<link rel="stylesheet" href="fonts/cairo.css?v=568">
<style>
*{box-sizing:border-box}
body{margin:0;background:#f7f5ee;color:#1f2f28;font-family:'Cairo',system-ui,Tahoma,sans-serif;font-weight:600;line-height:1.8}
.wrap{max-width:1000px;margin:0 auto;padding:20px 16px 50px}
h1{font-size:clamp(24px,5vw,34px);font-weight:900;color:#0b2e22;margin:14px 0 6px}
.lead{font-size:15px;font-weight:700;color:#3a4a41;margin:0 0 18px}
section{background:#fffdf6;border:1.5px solid rgba(11,46,34,.14);border-radius:16px;padding:14px 16px;margin:0 0 14px}
h2{font-size:19px;font-weight:900;color:#0b2e22;margin:0 0 10px;padding-right:10px;border-right:5px solid #155f45;display:flex;align-items:center;gap:8px}
h2 .n{font-size:12.5px;font-weight:900;color:#8a6a15;background:#f6ecc9;border-radius:999px;padding:2px 9px}
ul{margin:0;padding:0;list-style:none;display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:6px 16px}
li{font-size:14.5px;font-weight:700;line-height:1.7}
a{color:#155f45;text-decoration:none}
a:hover{text-decoration:underline}
.top{margin:0 0 16px;font-size:14px;font-weight:800}
.top a{margin-left:14px;display:inline-block}
.foot{font-size:12.5px;color:#5c6b62;font-weight:700;text-align:center;margin-top:20px}
</style>
</head>
<body>
<div class="wrap">
<h1>خريطة الموقع</h1>
<p class="lead">كل صفحات اجرو تيك جروب في صفحة واحدة — %d صفحة. لو بتدور على حاجة معينة، دي أسرع طريقة توصلها.</p>
<p class="top"><a href="index.html">الرئيسية</a><a href="crops.html">فهرس المحاصيل</a><a href="diseases-index.html">فهرس الأمراض</a><a href="library.html">المكتبة</a><a href="ghersa.html">مجلة غرسة</a></p>
%s
<p class="foot">اجرو تيك جروب — م. كريم ربيع · مهندس مكافحة آفات</p>
</div>
</body>
</html>
'''%(total,'\n'.join(parts))
io.open('sitemap.html','w',encoding='utf-8').write(doc)
print('sitemap.html pages',total)
