#!/usr/bin/env python3
"""يبني sitemap.xml من ملفات الموقع الحقيقية: صفحات HTML المفهرسة + ملفات PDF.
بلا روابط بباراميترات (crop.html?c=...&d=...) — الصفحة دي ليها canonical من غير query،
فإدخالها بالباراميتر كان بيضخّم الخريطة ويكرّر نفس المحتوى."""
import os, glob, io, re
BASE='https://karim-rabie-4172.github.io/agrotech-diagnose/'
NOINDEX={'stats.html','voicetest.html'}
old={}
if os.path.exists('sitemap.xml'):
    s=io.open('sitemap.xml',encoding='utf-8').read()
    for m in re.finditer(r'<url>\s*<loc>([^<]+)</loc>\s*<lastmod>([^<]+)</lastmod>',s):
        old[m.group(1)]=m.group(2)
TODAY=os.environ.get('SITEMAP_TODAY','2026-12-12')
pages=[]
for f in glob.glob('*.html'):
    if f.startswith('_') or f in NOINDEX: continue
    t=io.open(f,encoding='utf-8',errors='ignore').read()
    if '</html>' not in t.lower(): continue
    if re.search(r'<meta\s+name="robots"[^>]*noindex',t[:4000]): continue
    pages.append(f)
pdfs=[f for f in glob.glob('pdf/*.pdf') if os.path.getsize(f)>2000]
pages += [f for f in glob.glob('en/*.html') if '</html>' in io.open(f,encoding='utf-8',errors='ignore').read().lower()]
urls=sorted(pages)+sorted(pdfs)
def prio(f):
    if f=='index.html': return '1.0','daily'
    if f in ('crops.html','library.html','diseases-index.html','ghersa.html','camera.html'): return '0.9','weekly'
    if f.startswith('article-'): return '0.6','monthly'
    if f.endswith('.pdf'): return '0.5','monthly'
    if f.startswith('en/'): return '0.7','monthly'
    return '0.8','weekly'
out=['<?xml version="1.0" encoding="UTF-8"?>','<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for f in urls:
    u=BASE+f
    p,c=prio(f)
    out.append('  <url><loc>%s</loc><lastmod>%s</lastmod><changefreq>%s</changefreq><priority>%s</priority></url>'%(u,old.get(u,TODAY),c,p))
out.append('</urlset>')
io.open('sitemap.xml','w',encoding='utf-8').write('\n'.join(out)+'\n')
print('pages',len(pages),'pdfs',len(pdfs),'total',len(urls))
