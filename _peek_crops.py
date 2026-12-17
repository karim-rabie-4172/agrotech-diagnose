import io, re
s = io.open('/downloads/hv2/crops.html', encoding='utf-8').read()
i = s.find('data-sec=')
print(repr(s[max(0, i - 400):i + 400]))
print('--- all sec values:', sorted(set(re.findall(r'data-sec="([a-z]+)"', s))))
print('--- tab-ish classes:', sorted(set(re.findall(r'class="([a-z0-9 _-]*tab[a-z0-9 _-]*)"', s)))[:10])
