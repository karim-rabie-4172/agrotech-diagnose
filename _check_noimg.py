import re, io
s = io.open('crop-eggplant.html', encoding='utf-8').read()
i = s.index('أمراض من غير صورة')
print(re.sub(r'<[^>]+>', ' | ', s[i:i + 800])[:750])
s2 = io.open('library-diseases.html', encoding='utf-8').read()
print('--- library NODATA count:', s2.count('"why":'))
print('product_names block in library JS:', 'مستحضرات مسجّلة' in s2)
print('toggle button:', 'fnoimg' in s2)
