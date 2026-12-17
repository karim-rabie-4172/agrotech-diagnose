import json, subprocess, tempfile, time, urllib.request
import websocket

PORT = 9721
prof = tempfile.mkdtemp()
p = subprocess.Popen(['google-chrome', '--headless=new', '--disable-gpu', '--remote-debugging-port=%d' % PORT,
                      '--remote-allow-origins=*', '--user-data-dir=' + prof, 'about:blank'],
                     stdout=open('/tmp/chrD.log', 'w'), stderr=subprocess.STDOUT)
d = None
for _ in range(150):
    try:
        d = json.load(urllib.request.urlopen('http://127.0.0.1:%d/json/list' % PORT, timeout=1))
        break
    except Exception:
        time.sleep(.1)
ws = websocket.create_connection(d[0]['webSocketDebuggerUrl'], timeout=60)
st = {'id': 0}


def run(m, **kw):
    st['id'] += 1
    i = st['id']
    ws.send(json.dumps(dict(id=i, method=m, params=kw)))
    while True:
        g = json.loads(ws.recv())
        if 'method' in g:
            continue
        if g.get('id') == i:
            return g['result']


def ev(e):
    r = run('Runtime.evaluate', expression=e, returnByValue=True, awaitPromise=True)
    return r['result'].get('value')


run('Runtime.enable')
run('Page.enable')
run('Emulation.setDeviceMetricsOverride', width=390, height=1000, deviceScaleFactor=1, mobile=True)
B = 'http://127.0.0.1:8821/amrad.html'
run('Page.navigate', url=B)
time.sleep(3)
ev("localStorage.setItem('ag-entered','1')")
run('Page.navigate', url=B + '?crop=cucumber')
time.sleep(6)
print('cards', ev("document.querySelectorAll('.fg-card').length"))
print('classes:', ev("(function(){return [].slice.call(document.querySelectorAll('.fg-card')).slice(0,5).map(function(c){return c.className}).join(' ; ')})()"))
print('json has bulletin:', ev("fetch('data/amrad/cucumber.json').then(function(r){return r.json()}).then(function(d){return d.filter(function(c){return c.bulletin}).length})"))
print('script src:', ev("(function(){return [].slice.call(document.querySelectorAll('script[src]')).map(function(s){return s.getAttribute('src')}).filter(function(s){return s.indexOf('amrad')>=0}).join(',')})()"))
p.terminate()
