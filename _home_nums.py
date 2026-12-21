import re
s = open('index.html', encoding='utf-8').read()
for pat in ['٦٨ محصول', '2,059', '٢٠٥٩']:
    for m in re.finditer(re.escape(pat), s):
        i = m.start()
        print('---', pat)
        print(re.sub(r'\s+', ' ', s[max(0, i - 160):i + 120]))
