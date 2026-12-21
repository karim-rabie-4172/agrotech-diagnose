import subprocess, re, sys, time, functools, threading, os, collections
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

PORT = 8955
hd = functools.partial(SimpleHTTPRequestHandler, directory='/tmp/agro')
srv = ThreadingHTTPServer(('127.0.0.1', PORT), hd)
threading.Thread(target=srv.serve_forever, daemon=True).start()
time.sleep(0.5)

page = sys.argv[1]
url = 'http://127.0.0.1:%d/%s' % (PORT, page)
out = subprocess.run(['google-chrome', '--headless=new', '--disable-gpu', '--no-sandbox',
                      '--virtual-time-budget=5000', '--dump-dom', url],
                     capture_output=True, text=True, timeout=100).stdout
open('/tmp/agro/_dom.html', 'w', encoding='utf-8').write(out)
print(page, 'dom len', len(out))
c = collections.Counter(re.findall(r'<(\w+)[^>]*class="([^"]*(?:am-card|t-cycle|ac-)[^"]*)"', out))
for k, v in c.most_common(8):
    print('  ', k, v)
print('total am-card:', len(re.findall(r'class="am-card', out)))
print('total t-cycle:', len(re.findall(r'class="t-cycle', out)))
i = out.find('id="amrad-crop-tomato"')
if i > 0:
    seg = out[i:i + 900000]
    print('in-block am-card:', len(re.findall(r'class="am-card', seg)))
    print('in-block articles:', len(re.findall(r'<article', seg)))
srv.shutdown()
