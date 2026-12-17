import base64, json, subprocess, tempfile, time, urllib.request, sys
import websocket

PORT = 9800
prof = tempfile.mkdtemp()
p = subprocess.Popen(['google-chrome', '--headless=new', '--disable-gpu',
                      '--remote-debugging-port=%d' % PORT, '--remote-allow-origins=*',
                      '--user-data-dir=' + prof, 'about:blank'],
                     stdout=open('/tmp/chrN.log', 'w'), stderr=subprocess.STDOUT)
d = None
for _ in range(200):
    try:
        d = json.load(urllib.request.urlopen('http://127.0.0.1:%d/json/list' % PORT, timeout=1))
        break
    except Exception:
        time.sleep(.1)
ws = websocket.create_connection(d[0]['webSocketDebuggerUrl'], timeout=90)
st = {'id': 0}


def run(m, **kw):
    st['id'] += 1
    i = st['id']
    ws.send(json.dumps(dict(id=i, method=m, params=kw)))
    while True:
        g = json.loads(ws.recv())
        if g.get('id') == i:
            return g['result']


def ev(e):
    return run('Runtime.evaluate', expression=e, returnByValue=True, awaitPromise=True)['result'].get('value')


run('Runtime.enable')
run('Page.enable')
run('Emulation.setDeviceMetricsOverride', width=390, height=1500, deviceScaleFactor=2, mobile=True)
run('Page.navigate', url=sys.argv[1])
time.sleep(3)
ev("(()=>{document.querySelectorAll('.ag-splash').forEach(e=>e.remove());return 1})()")
time.sleep(0.5)
print('pills:', ev("[...document.querySelectorAll('#pills .pl')].map(b=>b.textContent.trim())"))
ev("document.querySelector('[data-f=\"herb\"]').click()")
time.sleep(1.2)
print('visible cards after herb filter:', ev("[...document.querySelectorAll('#cgrid .cc')].filter(c=>c.style.display!=='none').map(c=>c.querySelector('h3').textContent.trim())"))
print('chip labels:', ev("[...document.querySelectorAll('#cgrid .cc')].filter(c=>c.style.display!=='none').map(c=>c.querySelector('.chip').textContent.trim()).slice(0,3)"))
s = run('Page.captureScreenshot', format='png')
open(sys.argv[2], 'wb').write(base64.b64decode(s['data']))
print('saved', sys.argv[2])
p.kill()
