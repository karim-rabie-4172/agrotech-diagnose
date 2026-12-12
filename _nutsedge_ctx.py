import io, re

s = io.open('weed-nutsedge.html', encoding='utf-8').read()
for m in re.finditer('نجيلي', s):
    a = max(0, m.start() - 90)
    print('---', repr(s[a:m.start() + 60]))
print('count:', s.count('نجيلي'))
