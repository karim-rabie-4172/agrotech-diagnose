import os, re, glob

pairs = [
    ('٢٠٥٩', '٢٢٥١'),
    ('2,059', '2,251'),
    ('٦٨ محصولًا', '٨٣ محصولًا'),
    ('٦٨ محصول', '٨٣ محصول'),
    ('68 محصولًا', '83 محصولًا'),
    ('68 محصول', '83 محصول'),
]

files = []
for f in glob.glob('*.html'):
    if f.startswith('_'):
        continue
    files.append(f)

changed = []
for f in files:
    s = open(f, encoding='utf-8').read()
    o = s
    for a, b in pairs:
        if a in s:
            s = s.replace(a, b)
    if s != o:
        open(f, 'w', encoding='utf-8').write(s)
        changed.append(f)

print('files changed:', len(changed))
print(changed[:40])

# verify
left = [f for f in files if re.search(r'٢٠٥٩|2,059|٦٨ محصول|68 محصول', open(f, encoding='utf-8').read())]
print('still containing old numbers:', left)
