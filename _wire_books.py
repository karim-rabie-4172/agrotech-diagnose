import io, re

# 1) sitemap entry
p = 'sitemap.xml'
s = io.open(p, encoding='utf-8').read()
url = 'https://karim-rabie-4172.github.io/agrotech-diagnose/books.html'
if 'books.html' not in s:
    m = re.search(r'(<url>\s*<loc>https://karim-rabie-4172\.github\.io/agrotech-diagnose/alerts\.html</loc>.*?</url>)', s, re.S)
    if m:
        s = s.replace(m.group(1), m.group(1) + '\n  <url><loc>%s</loc></url>' % url, 1)
    else:
        s = s.replace('</urlset>', '  <url><loc>%s</loc></url>\n</urlset>' % url, 1)
    io.open(p, 'w', encoding='utf-8').write(s)
    print('sitemap: books.html added')
else:
    print('sitemap: already there')

# 2) link from the library header (one inbound link)
p = '_build_library_diseases.py'
s = io.open(p, encoding='utf-8').read()
o = '<button type="submit" style="border:0;border-radius:999px;background:#c8a24a;color:#0b2e22;font:inherit;font-weight:900;padding:0 14px;cursor:pointer">بحث</button></form>'
assert s.count(o) == 1
s = s.replace(o, o + '<a href="books.html" style="margin:8px 0 0;display:inline-block;font-size:12.5px;font-weight:800;color:#0b2e22;background:#f4e4b6;border-radius:999px;padding:6px 12px;text-decoration:none">الكتب والملفات</a>', 1)
io.open(p, 'w', encoding='utf-8').write(s)
print('library: link to books.html added')
