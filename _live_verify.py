# -*- coding: utf-8 -*-
"""ينتظر نجاح آخر deploy ثم يتحقق من اللايف: أعداد الكروت + كروت النشرات + الصور + سطر المصدر + أخطاء الكونسول."""
import base64, json, os, subprocess, tempfile, time, urllib.request

TOK = open(os.path.expanduser('~/.vault/github-karim-rabie-4172-deploy-token-0d38da/password')).read().strip()
API = 'https://api.github.com/repos/karim-rabie-4172/agrotech-diagnose/actions/runs?per_page=2'
LIVE = 'https://karim-rabie-4172.github.io/agrotech-diagnose/amrad.html'


def gh(url):
    req = urllib.request.Request(url, headers={'Authorization': 'Bearer ' + TOK, 'User-Agent': 'agrotech'})
    return json.load(urllib.request.urlopen(req, timeout=20))


state = None
for i in range(7):
    try:
        r = gh(API)['workflow_runs'][0]
        state = (r['head_sha'][:8], r['status'], r['conclusion'])
    except Exception as e:
        state = ('err', str(e)[:60], '-')
    print(time.strftime('%H:%M:%S'), state, flush=True)
    if state[1] == 'completed' and state[2] == 'success':
        break
    time.sleep(10)

import websocket
PORT = 9690
prof = tempfile.mkdtemp()
p = subprocess.Popen(['google-chrome', '--headless=new', '--disable-gpu', '--remote-debugging-port=%d' % PORT,
                      '--remote-allow-origins=*', '--user-data-dir=' + prof, 'about:blank'],
                     stdout=open('/tmp/chrLive.log', 'w'), stderr=subprocess.STDOUT)
d = None
for _ in range(150):
    try:
        d = json.load(urllib.request.urlopen('http://127.0.0.1:%d/json/list' % PORT, timeout=1))
        break
    except Exception:
        time.sleep(.1)
ws = websocket.create_connection(d[0]['webSocketDebuggerUrl'], timeout=60)
st = {'id': 0}
errors = []


def run(m, **kw):
    st['id'] += 1
    i = st['id']
    ws.send(json.dumps(dict(id=i, method=m, params=kw)))
    while True:
        g = json.loads(ws.recv())
        if 'method' in g:
            if g['method'] == 'Runtime.exceptionThrown':
                errors.append('EXC ' + str(g['params']['exceptionDetails'].get('text')))
            if g['method'] == 'Log.entryAdded' and g['params']['entry'].get('level') == 'error':
                e = g['params']['entry']
                errors.append((e.get('text') or '')[:80] + ' @ ' + str(e.get('url') or '')[:90])
            continue
        if g.get('id') == i:
            return g['result']


def ev(e):
    return run('Runtime.evaluate', expression=e, returnByValue=True, awaitPromise=True)['result'].get('value')


run('Runtime.enable')
run('Page.enable')
run('Log.enable')
run('Emulation.setDeviceMetricsOverride', width=390, height=1000, deviceScaleFactor=2, mobile=True)
run('Page.navigate', url=LIVE + '?cb=' + str(int(time.time())))
time.sleep(3)
ev("localStorage.setItem('ag-entered','1')")
out = {}
for crop in ('potato', 'tomato', 'mango', 'maize', 'citrus', 'sugarbeet', 'onion', 'cucumber', 'strawberry'):
    run('Page.navigate', url=LIVE + '?crop=' + crop + '&cb=' + str(int(time.time())))
    time.sleep(4)
    out[crop] = {'count': ev("(function(){var e=document.getElementById('am-count');return e?e.textContent:'na'})()"),
                 'cards': ev("document.querySelectorAll('.fg-card').length")}
print(json.dumps(out, ensure_ascii=False))

# سكرين شوت ١: كارت نشرات بصور (بطاطس — الندوة المتأخرة)
run('Page.navigate', url=LIVE + '?crop=potato&cb=' + str(int(time.time())))
time.sleep(4)
ev("(function(){var s=document.getElementById('am-q'); s.value='الندوة المتأخرة'; s.dispatchEvent(new Event('input',{bubbles:true}))})()")
time.sleep(2)
info = {'potato_shown': ev("document.querySelectorAll('.fg-card').length"),
        'imgs': ev("(function(){var im=[].slice.call(document.querySelectorAll('.fg-card.bulletin img'));return im.length+'/'+im.filter(function(x){return x.naturalWidth>0}).length})()"),
        'imgw': ev("(function(){var im=document.querySelector('.fg-card.bulletin img'); if(!im) return 'none'; var r=im.getBoundingClientRect(); return Math.round(r.width)+'x'+Math.round(r.height)})()"),
        'src': ev("(function(){var s=document.querySelector('.fg-card.bulletin .am-src');return s?s.textContent.slice(0,120):'none'})()"),
        'acts': ev("(function(){var t=document.querySelector('.fg-card.bulletin .fg-table tbody');return t?t.children.length:0})()")}
print(json.dumps(info, ensure_ascii=False))
ev("(function(){var c=document.querySelector('.fg-card.bulletin'); if(c){var r=c.getBoundingClientRect(); window.scrollTo(0, r.top+window.scrollY-6)}})()")
time.sleep(1.5)
s = run('Page.captureScreenshot', format='png', captureBeyondViewport=True,
        clip={'x': 0, 'y': 0, 'width': 390, 'height': 1250, 'scale': 1})
open('/downloads/live-amrad-potato-390.png', 'wb').write(base64.b64decode(s['data']))

# سكرين شوت ٢: كارت بدون صور (مانجو)
run('Page.navigate', url=LIVE + '?crop=mango&cb=' + str(int(time.time())))
time.sleep(4)
ev("(function(){var s=document.getElementById('am-q'); s.value='البياض الدقيقي'; s.dispatchEvent(new Event('input',{bubbles:true}))})()")
time.sleep(2)
print('mango shown', ev("document.querySelectorAll('.fg-card').length"),
      '| why-badges', ev("document.querySelectorAll('.fg-card.bulletin .am-noimg-why').length"))
ev("(function(){var c=document.querySelector('.fg-card.bulletin'); if(c){var r=c.getBoundingClientRect(); window.scrollTo(0, r.top+window.scrollY-6)}})()")
time.sleep(1.5)
s = run('Page.captureScreenshot', format='png', captureBeyondViewport=True,
        clip={'x': 0, 'y': 0, 'width': 390, 'height': 1250, 'scale': 1})
open('/downloads/live-amrad-mango-390.png', 'wb').write(base64.b64decode(s['data']))
print('CONSOLE ERRORS:', len(errors), json.dumps(errors[:8], ensure_ascii=False))
p.terminate()
