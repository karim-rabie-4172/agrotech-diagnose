import re, collections
s = open('/tmp/agro/_dom.html', encoding='utf-8').read()
i = s.find('<details class="t-fold" open id="amrad-crop-tomato"')
if i < 0:
    i = s.find('id="amrad-crop-tomato"')
print('block start', i)
seg = s[i:i + 600000]
j = seg.find('</details>')
print('details end offset', j)
b = seg[:j if j > 0 else 20000]
print('block length', len(b))
c = collections.Counter(re.findall(r'class="([^"]+)"', b))
for k, v in c.most_common(12):
    print('  %-40s %d' % (k, v))
print('--- first 600 chars of block ---')
print(re.sub(r'\s+', ' ', b[:600]))
