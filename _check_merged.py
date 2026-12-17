import base64, json, subprocess, tempfile, time, urllib.request
import websocket

PORT = 9725
prof = tempfile.mkdtemp()
p = subprocess.Popen(['google-chrome', '--headless=new', '--disable-gpu', '--remote-debugging-port=%d' % PORT,
                      '--remote-allow-origins=*', '--user-data-dir=' + prof, 'about:blank'],
                     stdout=open('/tmp/chrM.log', 'w'), stderr=subprocess.STDOUT)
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
B = 'http://127.0.0.1:8827/amrad.html'
run('Page.navigate', url=B)
time.sleep(3)
ev("localStorage.setItem('ag-entered','1')")
for crop, q in [('rice', 'التبقع البني'), ('wheat', 'التفحم السائب'), ('cucumber', 'موزايك')]:
    run('Page.navigate', url=B + '?crop=' + crop)
    time.sleep(4)
    ev("(function(){var s=document.getElementById('am-q'); s.value=%s; s.dispatchEvent(new Event('input',{bubbles:true}))})()" % json.dumps(q, ensure_ascii=False))
    time.sleep(1.5)
    info = ev("""(function(){
      var c=document.querySelector('.fg-card.bulletin') || document.querySelector('.fg-card');
      if(!c) return {found:false};
      c.scrollIntoView({block:'start'});
      var ims=[].slice.call(c.querySelectorAll('.fg-media img, .am-thumbs img'));
      return {found:true, name:(c.querySelector('h2')||{}).textContent,
              imgs:ims.length+'/'+ims.filter(function(x){return x.naturalWidth>0}).length,
              acts:(c.querySelectorAll('.fg-table tbody tr').length),
              srcs:(c.querySelectorAll('.am-src').length)};
    })()""")
    print(crop, json.dumps(info, ensure_ascii=False)[:200], flush=True)
    time.sleep(1.5)
print('errors:', [e for e in errs if 'manifest' not in e])
p.terminate()
