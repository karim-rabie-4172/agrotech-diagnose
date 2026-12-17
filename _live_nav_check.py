import json, subprocess, tempfile, time, urllib.request
import websocket

LIVE = 'https://karim-rabie-4172.github.io/agrotech-diagnose/amrad.html'
PORT = 9705
prof = tempfile.mkdtemp()
p = subprocess.Popen(['google-chrome', '--headless=new', '--disable-gpu', '--remote-debugging-port=%d' % PORT,
                      '--remote-allow-origins=*', '--user-data-dir=' + prof, 'about:blank'],
                     stdout=open('/tmp/chrF.log', 'w'), stderr=subprocess.STDOUT)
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
                errs.append((g['params']['entry'].get('text') or '')[:50] + ' @ ' + str(g['params']['entry'].get('url') or '')[:70])
            continue
        if g.get('id') == i:
            return g['result']


def ev(e):
    return run('Runtime.evaluate', expression=e, returnByValue=True, awaitPromise=True)['result'].get('value')


run('Runtime.enable')
run('Page.enable')
run('Log.enable')
run('Emulation.setDeviceMetricsOverride', width=390, height=1000, deviceScaleFactor=1, mobile=True)
run('Page.navigate', url=LIVE + '?cb=%d' % int(time.time()))
time.sleep(3)
ev("localStorage.setItem('ag-entered','1')")
run('Page.navigate', url=LIVE + '?cb=%d' % int(time.time()))
time.sleep(5)
print('intro:', ev("(function(){var e=document.getElementById('am-intro-total');return e?e.textContent:'missing'})()"))
print('tiles:', ev("(function(){return [].slice.call(document.querySelectorAll('.nv-grid.g1 .nv-b')).map(function(b){return b.textContent.replace(/\\s+/g,' ').trim()}).join(' | ')})()"))
print('allbtn:', ev("(function(){var b=document.querySelector('.am-crop[data-crop=\"كل المحاصيل\"]'); if(!b) return 'missing'; b.click(); return 'clicked'})()"))
time.sleep(3)
print('allcards:', ev("document.querySelectorAll('.fg-card').length"), '| count:', ev("(function(){var e=document.getElementById('am-count');return e?e.textContent:'-'})()"))
print('errors:', len(errs), errs[:3])
p.terminate()
