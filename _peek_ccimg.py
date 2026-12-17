import io, re
s = io.open('/downloads/hv2/crop.html', encoding='utf-8').read()
i = s.find('cc-img')
print(repr(s[i - 260:i + 520]))
