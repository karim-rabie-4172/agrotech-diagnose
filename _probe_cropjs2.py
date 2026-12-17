import json, subprocess, tempfile, time, urllib.request, sys
import websocket

PORT = 9791
prof = tempfile.mkdtemp()
p = subprocess.Popen(['google-chrome', '--headless=new', '--disable-gpu',
                      '--remote-debugging-port=%d' % PORT, '--remote-allow-origins=*',
                      '--user-data-dir=' + prof, 'about:blank'],
                     stdout=open('/tmp/chrM.log', 'w'), stderr=subprocess.STDOUT)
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
run('Emulation.setDeviceMetricsOverride', width=390, height=1400, deviceScaleFactor=1, mobile=True)
run('Page.navigate', url=sys.argv[1])
time.sleep(4)
# افتح كل اللوحات عشان كل الصور تتحمّل
ev("document.querySelectorAll('.cc-panel').forEach(p=>p.removeAttribute('hidden'))")
time.sleep(1)
print('phytophthora imgs:', ev("[...document.querySelectorAll('img')].map(i=>i.getAttribute('src')).filter(s=>s&&s.indexOf('الفيوفثثورا')>-1)"))
print('count imgs per panel:', ev("[...document.querySelectorAll('.cc-panel')].map(p=>p.querySelectorAll('img').length).slice(0,20)"))
p.kill()
