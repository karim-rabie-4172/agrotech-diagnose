# يجعل سطر المصدر يلتف بدل ما الرابط الطويل يتقص عند حافة الكارت
import io,glob,re
n=0
for f in glob.glob('*.html'):
    s=io.open(f,encoding='utf-8').read()
    if '.am-src{' not in s: continue
    new=re.sub(r'\.am-src\{([^}]*)\}',
               lambda m: m.group(0) if 'overflow-wrap' in m.group(1)
               else '.am-src{%s;overflow-wrap:anywhere}' % m.group(1), s, count=1)
    if new!=s:
        io.open(f,'w',encoding='utf-8').write(new); n+=1
print('patched',n)
