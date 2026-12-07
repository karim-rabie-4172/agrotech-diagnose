import glob, re

n = 0
for f in glob.glob('*.html'):
    if f.startswith(('crop-', 'disease-')):
        continue
    s = open(f, encoding='utf-8').read()
    if '<span class="nav-quick">' not in s:
        continue
    head, rest = s.split('<span class="nav-quick">', 1)
    if 'rotation.html' in rest[:400]:
        continue
    s = head + '<span class="nav-quick"><a href="rotation.html?v=226">الدورة الزراعية</a>' + rest
    open(f, 'w', encoding='utf-8').write(s)
    n += 1
print('nav rotation added to', n)
