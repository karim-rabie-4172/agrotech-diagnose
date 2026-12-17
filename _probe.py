import base64, json, subprocess, tempfile, time, urllib.request, sys
import websocket

PORT = 9791
prof = tempfile.mkdtemp()
p = subprocess.Popen(['google-chrome', '--headless=new', '--disable-gpu',
                      '--remote-debugging-port=%d' % PORT, '--remote-allow-origins=*',
                      '--user-data-dir=' + prof, 'about:blank'],
                     stdout=open('/tmp/chrQ.log', 'w'), stderr=subprocess.STDOUT)
d = None
for _ in range(200):
    try:
        d = json.load(urllib.request.urlopen('http://127.0.0.1:%d/json/list' % PORT, timeout=1)); break
    except Exception:
        time.sleep(.1)
ws = websocket.create_connection(d[0]['webSocketDebuggerUrl'], timeout=90)
st = {'id': 0}
def run(m, **kw):
    st['id'] += 1; i = st['id']
    ws.send(json.dumps(dict(id=i, method=m, params=kw)))
    while True:
        g = json.loads(ws.recv())
        if g.get('id') == i: return g['result']
def ev(e):
    return run('Runtime.evaluate', expression=e, returnByValue=True, awaitPromise=True)['result'].get('value')

run('Runtime.enable'); run('Page.enable')
run('Emulation.setDeviceMetricsOverride', width=390, height=1200, deviceScaleFactor=2, mobile=True)
run('Page.navigate', url=sys.argv[1]); time.sleep(4)
ev("""(()=>{const b=[...document.querySelectorAll('button,a,div')].filter(x=>/اضغط للدخول/.test(x.textContent||''));b.forEach(x=>{try{x.click()}catch(e){}});
try{localStorage.setItem('agSplash','1')}catch(e){};const k=()=>document.querySelectorAll('.ag-splash').forEach(e=>e.remove());k();setTimeout(k,300);setTimeout(k,900);return 1})()""")
time.sleep(2)
print('imgs in main:', ev("document.querySelectorAll('main img').length"))
print('parent classes:', ev("[...document.querySelectorAll('img')].filter(i=>/amrad|disease-crops/.test(i.getAttribute('src')||'')).slice(0,6).map(i=>i.className+' < '+(i.parentElement.className||i.parentElement.tagName)).join(' | ')"))
print('dis-fig:', ev("document.querySelectorAll('.dis-fig').length"))
print('dis-thumb:', ev("document.querySelectorAll('.dis-thumb').length"))
print('strip:', ev("document.querySelectorAll('.dis-strip').length"))
print('sizes:', ev("[...document.querySelectorAll('.dis-fig img, .dis-thumb img')].map(i=>i.className+':'+Math.round(i.getBoundingClientRect().width)+'x'+Math.round(i.getBoundingClientRect().height)).join(' | ')"))
p.kill()
