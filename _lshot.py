import json, subprocess, tempfile, time, urllib.request, base64
import websocket
PORT = 9691
prof = tempfile.mkdtemp()
p = subprocess.Popen(['google-chrome', '--headless=new', '--disable-gpu', '--remote-debugging-port=%d' % PORT,
                      '--remote-allow-origins=*', '--user-data-dir=' + prof, 'about:blank'],
                     stdout=open('/tmp/chrS.log', 'w'), stderr=subprocess.STDOUT)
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
                e = g['params']['entry']
                errs.append((e.get('text') or '')[:60] + ' @ ' + str(e.get('url') or '')[:70])
            continue
        if g.get('id') == i:
            return g['result']


def ev(e):
    return run('Runtime.evaluate', expression=e, returnByValue=True, awaitPromise=True)['result'].get('value')


run('Runtime.enable')
run('Page.enable')
run('Log.enable')
run('Emulation.setDeviceMetricsOverride', width=390, height=1000, deviceScaleFactor=2, mobile=True)
B = 'http://127.0.0.1:8805/amrad.html'
run('Page.navigate', url=B)
time.sleep(3)
ev("localStorage.setItem('ag-entered','1')")
for crop, q, shot in [('potato', 'العفن البني أو الذبول البكتيري', '/downloads/local-potato-390.png'),
                      ('mango', 'البياض الدقيقي', '/downloads/local-mango-390.png')]:
    run('Page.navigate', url=B + '?crop=' + crop)
    time.sleep(4)
    print(crop, 'count', ev("(function(){var e=document.getElementById('am-count');return e?e.textContent:'na'})()"), flush=True)
    ev("(function(){var s=document.getElementById('am-q'); s.value=%s; s.dispatchEvent(new Event('input',{bubbles:true}))})()" % json.dumps(q, ensure_ascii=False))
    time.sleep(2)
    print('  shown', ev("document.querySelectorAll('.fg-card').length"),
          '| imgs', ev("(function(){var im=[].slice.call(document.querySelectorAll('.fg-card.bulletin img'));return im.length+'/'+im.filter(function(x){return x.naturalWidth>0}).length})()"),
          '| w', ev("(function(){var im=document.querySelector('.fg-card.bulletin img'); return im?Math.round(im.getBoundingClientRect().width):'none'})()"),
          '| src', ev("(function(){var s=document.querySelector('.fg-card.bulletin .am-src'); return s?s.textContent.slice(0,80):'none'})()"), flush=True)
    ev("(function(){var c=document.querySelector('.fg-card.bulletin'); if(c){var r=c.getBoundingClientRect(); window.scrollTo(0, r.top+window.scrollY-6)}})()")
    time.sleep(1.2)
    s = run('Page.captureScreenshot', format='png', captureBeyondViewport=True,
            clip={'x': 0, 'y': 0, 'width': 390, 'height': 1250, 'scale': 1})
    open(shot, 'wb').write(base64.b64decode(s['data']))
real = [e for e in errs if 'manifest' not in e and 'agrotech-diagnose/' not in e]
print('errors', len(real), real[:4], flush=True)
p.terminate()
