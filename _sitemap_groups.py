# -*- coding: utf-8 -*-
"""يحدّث sitemap.xml: يشيل لينكات المجاميع القديمة ويحط الجديدة."""
import io, re

base = 'https://karim-rabie-4172.github.io/agrotech-diagnose/'
pages = [p.strip() for p in io.open('/tmp/groups_pages.txt', encoding='utf-8').read().split('\n') if p.strip()]
s = io.open('sitemap.xml', encoding='utf-8').read()

# شيل أي لينك قديم للمجاميع
pat = re.compile(r'\s*<url><loc>' + re.escape(base) + r'(?:group-(?:hrac|frac|irac)-[^<]*|(?:hrac|frac|irac)\.html)</loc>.*?</url>', re.S)
s, n = pat.subn('', s)
print('removed old group urls:', n)

rows = []
for p in pages:
    if p in ('hrac.html', 'frac.html', 'irac.html'):
        rows.append('  <url><loc>%s%s</loc><lastmod>2026-12-13</lastmod><changefreq>monthly</changefreq><priority>0.7</priority></url>' % (base, p))
    else:
        rows.append('  <url><loc>%s%s</loc><lastmod>2026-12-13</lastmod><changefreq>monthly</changefreq><priority>0.5</priority></url>' % (base, p))
s = s.replace('</urlset>', '\n'.join(rows) + '\n</urlset>')
io.open('sitemap.xml', 'w', encoding='utf-8').write(s)
print('sitemap urls now:', s.count('<url>'))
