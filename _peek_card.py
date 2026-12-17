import io
s = io.open('/downloads/hv2/crop-pepper.html', encoding='utf-8').read()
i = s.find('الأنثراكنوز')
print(s[max(0, i - 1400):i + 500])
