import base64, json, subprocess, tempfile, time, urllib.request, sys
import websocket

PORT = 9781
prof = tempfile.mkdtemp()
p = subprocess.Popen(['google-chrome', '--headless=new', '--disable-gpu',
                      '--remote-debugging-port=%d' % PORT, '--remote-allow-origins=*',
                      '--user-data-dir=' + prof, 'about:blank'],
                     stdout=open('/tmp/chrJ.log', 'w'), stderr=subprocess.STDOUT)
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
url, out, scroll = sys.argv[1], sys.argv[2], float(sys.argv[3])
run('Page.navigate', url=url)
time.sleep(3)
ev("""(()=>{
  const st=document.createElement('style');
  st.textContent='.ag-splash{display:none!important;visibility:hidden!important}';
  document.head.appendChild(st);
  const kill=()=>document.querySelectorAll('.ag-splash').forEach(e=>e.remove());
  kill();
  new MutationObserver(kill).observe(document.body,{childList:true,subtree:true});
  document.body.style.overflow='auto';
  return 1;})()""")
time.sleep(1.0)
ev('window.scrollTo(0,%f)' % scroll)
time.sleep(1.5)
print('splash left:', ev("document.querySelectorAll('.ag-splash').length"), 'scrollY:', ev('window.scrollY'))
s = run('Page.captureScreenshot', format='png')
open(out, 'wb').write(base64.b64decode(s['data']))
print('saved', out)
p.kill()
