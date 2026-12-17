import base64, json, subprocess, tempfile, time, urllib.request
import websocket

LIVE = 'https://karim-rabie-4172.github.io/agrotech-diagnose/amrad.html'
PORT = 9731
prof = tempfile.mkdtemp()
p = subprocess.Popen(['google-chrome', '--headless=new', '--disable-gpu', '--remote-debugging-port=%d' % PORT,
                      '--remote-allow-origins=*', '--user-data-dir=' + prof, 'about:blank'],
                     stdout=open('/tmp/chrQ.log', 'w'), stderr=subprocess.STDOUT)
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
                errs.append((g['params']['entry'].get('text') or '')[:40] + ' @ ' + str(g['params']['entry'].get('url') or '')[:60])
            continue
        if g.get('id') == i:
            return g['result']


def ev(e):
    return run('Runtime.evaluate', expression=e, returnByValue=True, awaitPromise=True)['result'].get('value')


run('Runtime.enable')
run('Page.enable')
run('Log.enable')
run('Emulation.setDeviceMetricsOverride', width=390, height=1100, deviceScaleFactor=2, mobile=True)
run('Page.navigate', url=LIVE + '?cb=%d' % int(time.time()))
time.sleep(3)
ev("localStorage.setItem('ag-entered','1')")
run('Page.navigate', url=LIVE + '?cb=%d' % int(time.time()))
time.sleep(5)
print('intro:', ev("(function(){var e=document.getElementById('am-intro-total');return e?e.textContent:'missing'})()"), flush=True)

checks = [('garlic', 'العفن الأزرق', 'العفن الأزرق'),
          ('onion', 'العفن الأبيض', 'العفن الأبيض'),
          ('cucumber', 'الريزوكتونيا', 'الريزوكتونيا'),
          ('wheat', 'التفحم السائب', 'التفحم السائب')]
for crop, q, want in checks:
    run('Page.navigate', url=LIVE + '?crop=' + crop + '&cb=%d' % int(time.time()))
    time.sleep(3.5)
    ev("(function(){var s=document.getElementById('am-q'); s.value=%s; s.dispatchEvent(new Event('input',{bubbles:true}))})()" % json.dumps(q, ensure_ascii=False))
    time.sleep(1.5)
    info = ev("""(function(){
      var want=%s;
      var cards=[].slice.call(document.querySelectorAll('.fg-card'));
      var c=cards.filter(function(x){var h=x.querySelector('h2'); return h && h.textContent.indexOf(want)>=0;})[0];
      if(!c) return {found:false, n:cards.length};
      c.scrollIntoView({block:'center'});
      var ims=[].slice.call(c.querySelectorAll('.fg-media img, .am-thumbs img'));
      return {found:true, name:(c.querySelector('h2')||{}).textContent, imgs:ims.length,
              acts:c.querySelectorAll('.fg-table tbody tr').length,
              src:(c.querySelector('.am-src')||{}).textContent ? (c.querySelector('.am-src').textContent.slice(0,60)) : '-'};
    })()""" % json.dumps(want, ensure_ascii=False))
    print(crop, json.dumps(info, ensure_ascii=False)[:220], flush=True)

# سكرين شوت لكارت مدموج بصور (القمح — التفحم السائب)
run('Page.navigate', url=LIVE + '?crop=wheat&cb=%d' % int(time.time()))
time.sleep(3.5)
ev("(function(){var s=document.getElementById('am-q'); s.value='التفحم السائب'; s.dispatchEvent(new Event('input',{bubbles:true}))})()")
time.sleep(2)
ev("(function(){var im=document.querySelector('.fg-card .fg-media img'); if(im){var r=im.getBoundingClientRect(); window.scrollTo(0, r.top+window.scrollY-420);}})()")
time.sleep(3)
s = run('Page.captureScreenshot', format='png', captureBeyondViewport=False)
open('/downloads/live-merged-wheat-390.png', 'wb').write(base64.b64decode(s['data']))
print('ERRORS', len(errs), errs[:3], flush=True)
p.terminate()
