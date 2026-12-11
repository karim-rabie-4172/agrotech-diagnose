#!/usr/bin/env python3
"""يبني sitemap-images.xml من صور الصفحات الحقيقية.
بلا روابط بباراميترات (crop.html?c=...) — دي كانت بتخلي جوجل يفشل في جلب الملف."""
import io,os,re,glob,html
BASE='https://karim-rabie-4172.github.io/agrotech-diagnose/'
NOINDEX={'stats.html','voicetest.html','offline.html','sitemap.html'}
pages=[f for f in glob.glob('*.html') if not f.startswith('_') and f not in NOINDEX]
pages+=[f for f in glob.glob('en/*.html')]
out=['<?xml version="1.0" encoding="UTF-8"?>',
     '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">']
n_pages=0; n_imgs=0
for f in sorted(pages):
    s=io.open(f,encoding='utf-8',errors='ignore').read()
    if '</html>' not in s.lower(): continue
    srcs=re.findall(r'<img[^>]+src="([^"]+)"',s)
    imgs=[]
    for src in srcs:
        if src.startswith('http') or src.startswith('data:') or '/icons/' in src: continue
        if not re.search(r'\.(jpe?g|png|webp)$',src,re.I): continue
        p=os.path.normpath(os.path.join(os.path.dirname(f),src)) if '/' in f else src
        p=p.lstrip('./')
        if not os.path.exists(p): continue
        u=BASE+p.replace('\\','/')
        if u in imgs: continue
        imgs.append(u)
        if len(imgs)>=10: break
    if not imgs: continue
    alt=re.search(r'<title>(.*?)</title>',s,re.S)
    title=html.unescape(re.sub(r'\s+',' ',alt.group(1))).strip() if alt else f
    title=re.split(r'\s*[|—]\s*',title)[0][:100]
    body=['  <url><loc>%s%s</loc>'%(BASE,f)]
    for u in imgs:
        body.append('    <image:image><image:loc>%s</image:loc><image:title>%s</image:title></image:image>'%(u,html.escape(title)))
    body.append('  </url>')
    out.append('\n'.join(body)); n_pages+=1; n_imgs+=len(imgs)
out.append('</urlset>')
io.open('sitemap-images.xml','w',encoding='utf-8').write('\n'.join(out)+'\n')
print('pages',n_pages,'images',n_imgs)
