import base64, json, subprocess, tempfile, time, urllib.request
import websocket

PORT = 9717
prof = tempfile.mkdtemp()
p = subprocess.Popen(['google-chrome', '--headless=new', '--disable-gpu', '--remote-debugging-port=%d' % PORT,
                      '--remote-allow-origins=*', '--user-data-dir=' + prof, 'about:blank'],
                     stdout=open('/tmp/chrV.log', 'w'), stderr=subprocess.STDOUT)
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
B = 'http://127.0.0.1:8821/amrad.html'
run('Page.navigate', url=B)
time.sleep(3)
ev("localStorage.setItem('ag-entered','1')")
cases = [('cucumber', 'الفيوزاريومي', 'الذبول الفيوزاريومي', '/downloads/local-cucumber-ucipm.png'),
         ('citrus', 'العفن الأخضر', 'العفن الأخضر', '/downloads/local-citrus-ucipm.png')]
for crop, q, want, shot in cases:
    run('Page.navigate', url=B + '?crop=' + crop)
    time.sleep(4)
    ev("(function(){var s=document.getElementById('am-q'); s.value=%s; s.dispatchEvent(new Event('input',{bubbles:true}))})()" % json.dumps(q, ensure_ascii=False))
    time.sleep(1.5)
    info = ev("""(function(){
      var want=%s;
      var cards=[].slice.call(document.querySelectorAll('.fg-card.bulletin'));
      var c=cards.filter(function(x){var h=x.querySelector('h2'); return h && h.textContent.indexOf(want)>=0;})[0] || cards[0];
      if(!c) return {found:false};
      c.scrollIntoView({block:'start'});
      var ims=[].slice.call(c.querySelectorAll('.fg-media img, .am-main'));
      var m=ims[0];
      return {found:true, name:(c.querySelector('h2')||{}).textContent,
              imgs:ims.length+'/'+ims.filter(function(x){return x.naturalWidth>0}).length,
              dims:m?Math.round(m.getBoundingClientRect().width)+'x'+Math.round(m.getBoundingClientRect().height)+' nat '+m.naturalWidth+'x'+m.naturalHeight:'-',
              src:(c.querySelector('.am-src')||{}).textContent};
    })()""" % json.dumps(want, ensure_ascii=False))
    print(crop, json.dumps(info, ensure_ascii=False)[:260], flush=True)
    time.sleep(2)
    s = run('Page.captureScreenshot', format='png', captureBeyondViewport=False)
    open(shot, 'wb').write(base64.b64decode(s['data']))
print('errors:', [e for e in errs if 'manifest' not in e])
p.terminate()
