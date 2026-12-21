import re
s = open('crops-pro.html', encoding='utf-8').read()
i = s.find('cp-list')
print('cp-list at', i)
print(re.sub(r'\s+', ' ', s[max(0, i - 700):i + 260]))
print('--- after ol ---')
j = s.find('</ol>', i)
print(re.sub(r'\s+', ' ', s[j:j + 300]))
