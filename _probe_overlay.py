import base64, json, subprocess, tempfile, time, urllib.request, sys
import websocket

PORT = 9777
prof = tempfile.mkdtemp()
p = subprocess.Popen(['google-chrome', '--headless=new', '--disable-gpu',
                      '--remote-debugging-port=%d' % PORT, '--remote-allow-origins=*',
                      '--user-data-dir=' + prof, 'about:blank'],
                     stdout=open('/tmp/chrI.log', 'w'), stderr=subprocess.STDOUT)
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
run('Emulation.setDeviceMetricsOverride', width=390, height=1400, deviceScaleFactor=2, mobile=True)
run('Page.navigate', url=sys.argv[1])
time.sleep(4)
print(ev("""(()=>{const out=[];document.querySelectorAll('body > *').forEach(e=>{const s=getComputedStyle(e);out.push([e.tagName,e.id||'',(e.className||'').toString().slice(0,40),s.position,s.zIndex,s.display]);});return JSON.stringify(out)})()"""))
print('--- fixed overlays:')
print(ev("""(()=>{const out=[];document.querySelectorAll('*').forEach(e=>{const s=getComputedStyle(e);if((s.position==='fixed'||s.position==='absolute')&&parseInt(s.zIndex||0)>50&&s.display!=='none'){out.push([e.tagName,e.id||'',(e.className||'').toString().slice(0,40),s.zIndex,e.getBoundingClientRect().height|0]);}});return JSON.stringify(out.slice(0,15))})()"""))
p.kill()
