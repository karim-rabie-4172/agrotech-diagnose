import base64, json, subprocess, tempfile, time, urllib.request
import websocket

PORT = 9709
prof = tempfile.mkdtemp()
p = subprocess.Popen(['google-chrome', '--headless=new', '--disable-gpu', '--remote-debugging-port=%d' % PORT,
                      '--remote-allow-origins=*', '--user-data-dir=' + prof, 'about:blank'],
                     stdout=open('/tmp/chrG.log', 'w'), stderr=subprocess.STDOUT)
d = None
for _ in range(150):
    try:
        d = json.load(urllib.request.urlopen('http://127.0.0.1:%d/json/list' % PORT, timeout=1))
        break
    except Exception:
        time.sleep(.1)
ws = websocket.create_connection(d[0]['webSocketDebuggerUrl'], timeout=60)
st = {'id': 0}
errs = []


def run(m, **kw):
    st['id'] += 1
    i = st['id']
    ws.send(json.dumps(dict(id=i, method=m, params=kw)))
    while True:
        g = json.loads(ws.recv())
        if 'method' in g:
            if g['method'] == 'Runtime.exceptionThrown':
                errs.append('EXC ' + str(g['params']['exceptionDetails'].get('text')))
            continue
        if g.get('id') == i:
            return g['result']


def ev(e):
    return run('Runtime.evaluate', expression=e, returnByValue=True, awaitPromise=True)['result'].get('value')


run('Runtime.enable')
run('Page.enable')
run('Emulation.setDeviceMetricsOverride', width=390, height=1100, deviceScaleFactor=1, mobile=True)
U = 'http://127.0.0.1:8815/amrad.html'
run('Page.navigate', url=U)
time.sleep(3)
ev("localStorage.setItem('ag-entered','1')")
run('Page.navigate', url=U)
time.sleep(5)
print('intro:', ev("(function(){var e=document.getElementById('am-intro-total');return e?e.textContent:'missing'})()"))
print('picker buttons:', ev("document.querySelectorAll('.am-crop').length"))
print('sorghum:', ev("document.querySelectorAll('.am-crop[data-key=\"sorghum\"]').length"),
      '| grain:', ev("document.querySelectorAll('.am-crop[data-crop=\"محاصيل الحبوب\"]').length"))
print('wheat count:', ev("(function(){return document.querySelectorAll('.am-crop[data-key=\"wheat\"] .ct').length})()"))
print('errors:', [e for e in errs if 'manifest' not in e])
run('Page.navigate', url=U + '?crop=wheat')
time.sleep(4)
print('wheat cards:', ev("(function(){var e=document.getElementById('am-count');return e?e.textContent:'-'})()"))
p.terminate()
