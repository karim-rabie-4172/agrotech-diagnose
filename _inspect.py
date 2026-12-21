import re
s = open('crop-tomato.html', encoding='utf-8').read()
i = s.find('id="all-amrad"')
blk = s[i:i+200000]
end = blk.find('<!-- amrad-crop-tomato:end')
print('block len', len(blk), 'end marker at', end)
b = blk[:end if end > 0 else 5000]
# tag census
import collections
c = collections.Counter(re.findall(r'<(\w+)[^>]*class="([^"]+)"', b))
for k, v in c.most_common(15):
    print(k, v)
print('--- sample of first card-ish chunk ---')
j = b.find('am-grid')
print(re.sub(r'\s+', ' ', b[j:j+700]))
