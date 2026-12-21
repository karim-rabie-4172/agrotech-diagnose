import subprocess, re, collections, json, sys
page = sys.argv[1]
out = subprocess.run(['google-chrome','--headless=new','--disable-gpu','--no-sandbox','--virtual-time-budget=6000','--dump-dom','file:///tmp/agro/'+page], capture_output=True, text=True, timeout=100).stdout
open('/tmp/agro/_dom.html','w',encoding='utf-8').write(out)
c = collections.Counter(re.findall(r'<(\w+)[^>]*class="([^"]*am-card[^"]*|[^"]*t-cycle[^"]*)"', out))
print(page, 'dom len', len(out))
for k,v in c.most_common(10): print('  ', k, v)
# count inside #amrad-crop-tomato
i = out.find('id="amrad-crop-tomato"')
if i>0:
    seg = out[i:i+400000]
    print('am-card in block:', len(re.findall(r'class="am-card', seg)))
    print('article count in block:', len(re.findall(r'<article', seg)))
