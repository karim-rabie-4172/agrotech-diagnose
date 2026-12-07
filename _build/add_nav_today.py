import glob, subprocess

n = 0
for f in glob.glob('*.html'):
    if f.startswith(('crop-', 'disease-')):
        continue
    s = open(f, encoding='utf-8').read()
    if '<span class="nav-quick">' not in s:
        continue
    head, rest = s.split('<span class="nav-quick">', 1)
    if 'today.html' in rest[:200]:
        continue
    s = head + '<span class="nav-quick"><a href="today.html?v=227">النهاردة</a>' + rest
    open(f, 'w', encoding='utf-8').write(s)
    n += 1
print('nav today added', n)
