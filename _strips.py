import re
s = open('index.html', encoding='utf-8').read()
i = s.find('النسخة الاحترافية')
print(re.sub(r'\s+', ' ', s[max(0, i - 1400):i + 400]))
