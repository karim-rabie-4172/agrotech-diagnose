import io
s = io.open('/downloads/hv2/crop.html', encoding='utf-8').read()
i = s.find("cc-img\" src=\"'+esc(e.img)")
print('idx', i)
print(repr(s[i - 200:i + 700]))
