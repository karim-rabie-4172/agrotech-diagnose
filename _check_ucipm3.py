import base64, json, subprocess, tempfile, time, urllib.request
import websocket

PORT = 9719
prof = tempfile.mkdtemp()
p = subprocess.Popen(['google-chrome', '--headless=new', '--disable-gpu', '--remote-debugging-port=%d' % PORT,
                      '--remote-allow-origins=*', '--user-data-dir=' + prof, 'about:blank'],
                     stdout=open('/tmp/chrW.log', 'w'), stderr=subprocess.STDOUT)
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
run('Page.navigate', url=B + '?crop=cucumber')
time.sleep(6)
print('total cards:', ev("document.querySelectorAll('.fg-card').length"),
      '| bulletin:', ev("document.querySelectorAll('.fg-card.bulletin').length"), flush=True)
print('names:', ev("(function(){return [].slice.call(document.querySelectorAll('.fg-card h2')).slice(0,6).map(function(h){return h.textContent}).join(' | ')})()"), flush=True)
print('pager:', ev("(function(){var b=document.getElementById('am-pager'); return b? (b.hidden?'hidden':b.textContent):'-'})()"), flush=True)
# ابحث عن الكارت اللي فيه صورة نشرة
info = ev("""(function(){
  var cards=[].slice.call(document.querySelectorAll('.fg-card'));
  var c=cards.filter(function(x){return x.querySelector('.fg-media img');})[0];
  if(!c) return {found:false, n:cards.length};
  c.scrollIntoView({block:'start'});
  var im=c.querySelector('.fg-media img');
  return {found:true, name:(c.querySelector('h2')||{}).textContent,
          imgs:im?Math.round(im.getBoundingClientRect().width)+'x'+Math.round(im.getBoundingClientRect().height)+' nat '+im.naturalWidth+'x'+im.naturalHeight:'-',
          src:(c.querySelector('.am-src')||{}).textContent};
})()""")
print('card:', json.dumps(info, ensure_ascii=False)[:250], flush=True)
time.sleep(2)
s = run('Page.captureScreenshot', format='png', captureBeyondViewport=False)
open('/downloads/local-cucumber-ucipm.png', 'wb').write(base64.b64decode(s['data']))
print('errors:', [e for e in errs if 'manifest' not in e])
p.terminate()
