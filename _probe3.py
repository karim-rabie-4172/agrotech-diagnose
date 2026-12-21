import subprocess, re, sys, time, functools, threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

PORT = 8956
hd = functools.partial(SimpleHTTPRequestHandler, directory='/tmp/agro')
srv = ThreadingHTTPServer(('127.0.0.1', PORT), hd)
threading.Thread(target=srv.serve_forever, daemon=True).start()
time.sleep(0.5)

page = sys.argv[1]
# write a copy with an auto-scroll script
src = open('/tmp/agro/' + page, encoding='utf-8').read()
inj = ('<script>var n=0;function step(){window.scrollTo(0,document.body.scrollHeight*Math.min(1,n/12));'
       'n++;if(n<14)setTimeout(step,250);}setTimeout(step,300);</script></body>')
open('/tmp/agro/_scrollcopy.html', 'w', encoding='utf-8').write(src.replace('</body>', inj, 1))

url = 'http://127.0.0.1:%d/_scrollcopy.html' % PORT
out = subprocess.run(['google-chrome', '--headless=new', '--disable-gpu', '--no-sandbox',
                      '--virtual-time-budget=9000', '--dump-dom', url],
                     capture_output=True, text=True, timeout=100).stdout
open('/tmp/agro/_dom2.html', 'w', encoding='utf-8').write(out)
print(page, 'dom len', len(out))
for cls in ['am-card', 't-cycle', 'ac-card', 'am-grid']:
    print('  %-8s %d' % (cls, len(re.findall('class="' + cls, out))))
srv.shutdown()
