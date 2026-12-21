import subprocess, time, functools, threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

PORT = 8957
hd = functools.partial(SimpleHTTPRequestHandler, directory='/tmp/agro')
srv = ThreadingHTTPServer(('127.0.0.1', PORT), hd)
threading.Thread(target=srv.serve_forever, daemon=True).start()
time.sleep(0.5)

src = open('/tmp/agro/crops-pro.html', encoding='utf-8').read()
test = ('<script>setTimeout(function(){var b=document.querySelector(".cp-row[data-href]");'
        'b.click();setTimeout(function(){document.title="URL="+location.pathname+"|"+document.title;},900);},600);</script></body>')
open('/tmp/agro/_clicktest.html', 'w', encoding='utf-8').write(src.replace('</body>', test, 1))

url = 'http://127.0.0.1:%d/_clicktest.html' % PORT
out = subprocess.run(['google-chrome', '--headless=new', '--disable-gpu', '--no-sandbox',
                      '--virtual-time-budget=8000', '--dump-dom', url],
                     capture_output=True, text=True, timeout=100).stdout
import re
m = re.search(r'<title>([^<]*)</title>', out)
print('after click ->', m.group(1)[:120] if m else 'no title')
srv.shutdown()
