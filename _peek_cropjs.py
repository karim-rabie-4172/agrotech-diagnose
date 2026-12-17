import io
s = io.open('/downloads/hv2/crop.html', encoding='utf-8').read()
import re
for m in re.finditer(r'img2', s):
    print('---', m.start())
    print(s[max(0, m.start() - 300):m.start() + 420].replace('\n', ' '))
