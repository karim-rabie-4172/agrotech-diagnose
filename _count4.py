import re, collections
s = open('amrad-index.html', encoding='utf-8').read()
print('li total:', len(re.findall(r'<li', s)))
print('crop sections:', len(re.findall(r'class="crop"', s)))
# count li per crop block
blocks = re.split(r'<section class="crop"', s)[1:]
print('blocks:', len(blocks))
tot = 0
per = []
for b in blocks:
    n = len(re.findall(r'<li', b))
    m = re.search(r'<h2[^>]*>(.*?)</h2>', b, re.S)
    name = re.sub(r'<[^>]+>', '', m.group(1)).strip() if m else '?'
    per.append((name[:24], n))
    tot += n
print('sum li in crop blocks:', tot)
print('first 5:', per[:5])
print('sum of all li:', sum(n for _, n in per))
# any stated totals on the page?
for m in re.finditer(r'(\d[\d,\.]*)\s*(مرض|بطاقة|كارت|مدخل)', s):
    print('stated:', m.group(0)[:40])
