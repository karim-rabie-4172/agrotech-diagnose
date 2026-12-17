import json, subprocess, tempfile, time, urllib.request, sys
import websocket

PORT = 9782
prof = tempfile.mkdtemp()
p = subprocess.Popen(['google-chrome', '--headless=new', '--disable-gpu',
                      '--remote-debugging-port=%d' % PORT, '--remote-allow-origins=*',
                      '--user-data-dir=' + prof, 'about:blank'],
                     stdout=open('/tmp/chrK.log', 'w'), stderr=subprocess.STDOUT)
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
time.sleep(3)
print('at 390,700 ->', ev("(()=>{const e=document.elementFromPoint(390,700);return e?[e.tagName,e.id,(e.className||'').toString().slice(0,50)].join('|'):'none'})()"))
print('chain:', ev("""(()=>{let e=document.elementFromPoint(390,700),out=[];while(e&&out.length<8){out.push(e.tagName+'.'+(e.className||'').toString().slice(0,30));e=e.parentElement}return out.join(' < ')})()"""))
print('title:', ev('document.title'))
print('bodyTextHead:', (ev('document.body.innerText') or '')[:200].replace('\n', ' / '))
p.kill()
