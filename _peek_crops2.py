import io
s = io.open('/downloads/hv2/crops.html', encoding='utf-8').read()
i = s.find('قلية</button>')
print(repr(s[max(0, i - 1100):i + 30]))
