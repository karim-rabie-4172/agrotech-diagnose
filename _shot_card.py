import base64, json, subprocess, tempfile, time, urllib.request, sys
import websocket

PORT = 9783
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
run('Emulation.setDeviceMetricsOverride', width=390, height=1200, deviceScaleFactor=2, mobile=True)
url, out, needle = sys.argv[1], sys.argv[2], sys.argv[3]
run('Page.navigate', url=url)
time.sleep(3)
ev("""(()=>{
  const btns=[...document.querySelectorAll('button,a,div')].filter(b=>/اضغط للدخول/.test(b.textContent||''));
  btns.forEach(b=>{try{b.click()}catch(e){}});
  try{localStorage.setItem('agSplash','1');localStorage.setItem('ag_splash_seen','1');}catch(e){}
  const kill=()=>document.querySelectorAll('.ag-splash').forEach(e=>e.remove());
  kill(); setTimeout(kill,300); setTimeout(kill,1200);
  document.body.style.overflow='auto';
  document.documentElement.style.overflow='auto';
  return 1;})()""")
time.sleep(2.5)
res = ev("""(()=>{
  const nd=%s;
  let el=null;
  if(nd){el=[...document.querySelectorAll('img')].find(i=>decodeURIComponent(i.getAttribute('src')||'').includes(nd));}
  if(!el){el=[...document.querySelectorAll('h1,h2,h3,h4,div,span')].find(x=>x.children.length===0 && (x.textContent||'').trim()===nd);}
  if(!el){return 'not found';}
  el.scrollIntoView({block:'center'});
  const r=el.getBoundingClientRect();
  return JSON.stringify({top:r.top, y:window.scrollY, tag:el.tagName});
})()""" % json.dumps(needle, ensure_ascii=False))
print('locate:', res)
time.sleep(1.5)
ev("window.scrollBy(0,-140)")
time.sleep(1.0)
print('splash left:', ev("document.querySelectorAll('.ag-splash').length"), 'scrollY:', ev('window.scrollY'))
s = run('Page.captureScreenshot', format='png')
open(out, 'wb').write(base64.b64decode(s['data']))
print('saved', out)
p.kill()
