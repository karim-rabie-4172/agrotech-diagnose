import io, re, os
s = io.open('sitemap.xml', encoding='utf-8').read()
urls = re.findall(r'<loc>https://karim-rabie-4172.github.io/agrotech-diagnose/([^<]+)</loc>', s)
g = [u for u in urls if u.startswith('group-') or u in ('hrac.html', 'frac.html', 'irac.html')]
print('group-ish urls:', len(g))
print('missing files:', [u for u in g if not os.path.exists(u)][:10])
print('dups:', len(g) - len(set(g)))
