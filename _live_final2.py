import base64, json, subprocess, tempfile, time, urllib.request
import websocket

LIVE = 'https://karim-rabie-4172.github.io/agrotech-diagnose/amrad.html'
PORT = 9711
prof = tempfile.mkdtemp()
p = subprocess.Popen(['google-chrome', '--headless=new', '--disable-gpu', '--remote-debugging-port=%d' % PORT,
                      '--remote-allow-origins=*', '--user-data-dir=' + prof, 'about:blank'],
                     stdout=open('/tmp/chrZ.log', 'w'), stderr=subprocess.STDOUT)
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
            if g['method'] == 'Log.entryAdded' and g['params']['entry'].get('level') == 'error':
                errs.append((g['params']['entry'].get('text') or '')[:40] + ' @ ' + str(g['params']['entry'].get('url') or '')[:60])
            continue
        if g.get('id') == i:
            return g['result']


def ev(e):
    return run('Runtime.evaluate', expression=e, returnByValue=True, awaitPromise=True)['result'].get('value')


run('Runtime.enable')
run('Page.enable')
run('Log.enable')
run('Emulation.setDeviceMetricsOverride', width=390, height=1100, deviceScaleFactor=2, mobile=True)
run('Page.navigate', url=LIVE + '?cb=%d' % int(time.time()))
time.sleep(3)
ev("localStorage.setItem('ag-entered','1')")
run('Page.navigate', url=LIVE + '?cb=%d' % int(time.time()))
time.sleep(5)
print('intro:', ev("(function(){var e=document.getElementById('am-intro-total');return e?e.textContent:'missing'})()"), flush=True)
print('buttons:', ev("document.querySelectorAll('.am-crop').length"),
      '| sorghum:', ev("document.querySelectorAll('.am-crop[data-key=\"sorghum\"]').length"),
      '| grain:', ev("document.querySelectorAll('.am-crop[data-crop=\"محاصيل الحبوب\"]').length"), flush=True)
counts = {}
for crop in ('wheat', 'sorghum', 'rice', 'sesame', 'garlic', 'olive', 'cotton'):
    run('Page.navigate', url=LIVE + '?crop=' + crop + '&cb=%d' % int(time.time()))
    time.sleep(3)
    counts[crop] = ev("(function(){var e=document.getElementById('am-count');return e?e.textContent:'-'})()")
print('counts:', json.dumps(counts, ensure_ascii=False), flush=True)
run('Page.navigate', url=LIVE + '?cb=%d' % int(time.time()))
time.sleep(4)
ev("(function(){var e=document.getElementById('am-intro-total'); if(e){var r=e.getBoundingClientRect(); window.scrollTo(0, r.top+window.scrollY-200)}})()")
time.sleep(1.5)
s = run('Page.captureScreenshot', format='png', captureBeyondViewport=False)
open('/downloads/live-2202-390.png', 'wb').write(base64.b64decode(s['data']))
print('ERRORS', len(errs), errs[:3], flush=True)
p.terminate()
