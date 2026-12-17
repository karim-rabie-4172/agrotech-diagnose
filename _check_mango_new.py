import base64, json, subprocess, tempfile, time, urllib.request
import websocket

PORT = 9733
prof = tempfile.mkdtemp()
p = subprocess.Popen(['google-chrome', '--headless=new', '--disable-gpu', '--remote-debugging-port=%d' % PORT,
                      '--remote-allow-origins=*', '--user-data-dir=' + prof, 'about:blank'],
                     stdout=open('/tmp/chrMg.log', 'w'), stderr=subprocess.STDOUT)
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
run('Emulation.setDeviceMetricsOverride', width=390, height=1000, deviceScaleFactor=2, mobile=True)
B = 'http://127.0.0.1:8831/amrad.html'
run('Page.navigate', url=B)
time.sleep(3)
ev("localStorage.setItem('ag-entered','1')")
run('Page.navigate', url=B + '?crop=mango')
time.sleep(5)
print('mango count', ev("(function(){var e=document.getElementById('am-count');return e?e.textContent:'-'})()"))
print('bulletin imgs', ev("(function(){var im=[].slice.call(document.querySelectorAll('.fg-card.bulletin img'));return im.length+'/'+im.filter(function(x){return x.naturalWidth>0}).length})()"))
ev("(function(){var s=document.getElementById('am-q'); s.value='العفن الهبابي'; s.dispatchEvent(new Event('input',{bubbles:true}))})()")
time.sleep(2)
ev("(function(){var im=document.querySelector('.fg-card.bulletin .fg-media img'); if(im){var r=im.getBoundingClientRect(); window.scrollTo(0,r.top+window.scrollY-420)}})()")
time.sleep(2.5)
s = run('Page.captureScreenshot', format='png', captureBeyondViewport=False)
open('/downloads/local-mango-new.png', 'wb').write(base64.b64decode(s['data']))
print('errors', [e for e in errs if 'manifest' not in e])
p.terminate()
