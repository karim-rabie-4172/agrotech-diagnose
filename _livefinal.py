# -*- coding: utf-8 -*-
"""تحقق نهائي من اللايف: تمرير للكارت ثم قياس تحميل الصور + سكرين شوت + أخطاء كونسول."""
import base64, json, subprocess, tempfile, time, urllib.request

import websocket

LIVE = 'https://karim-rabie-4172.github.io/agrotech-diagnose/amrad.html'
PORT = 9697
prof = tempfile.mkdtemp()
p = subprocess.Popen(['google-chrome', '--headless=new', '--disable-gpu', '--remote-debugging-port=%d' % PORT,
                      '--remote-allow-origins=*', '--user-data-dir=' + prof, 'about:blank'],
                     stdout=open('/tmp/chrLv2.log', 'w'), stderr=subprocess.STDOUT)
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
                errors.append((e.get('text') or '')[:60] + ' @ ' + str(e.get('url') or '')[:80])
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

cases = [('potato', 'العفن البني أو الذبول البكتيري', '/downloads/live-potato-390.png'),
         ('onion', 'عفن الجذور القرنفلي', '/downloads/live-onion-390.png')]
for crop, q, shot in cases:
    run('Page.navigate', url=LIVE + '?crop=' + crop + '&cb=' + str(int(time.time())))
    time.sleep(3.5)
    ev("(function(){var s=document.getElementById('am-q'); s.value=%s; s.dispatchEvent(new Event('input',{bubbles:true}))})()" % json.dumps(q, ensure_ascii=False))
    time.sleep(1.5)
    ev("(function(){var c=document.querySelector('.fg-card.bulletin'); if(c){var r=c.getBoundingClientRect(); window.scrollTo(0, r.top+window.scrollY-6)}})()")
    time.sleep(3)
    info = {
        'crop': crop,
        'count': ev("(function(){var e=document.getElementById('am-count');return e?e.textContent:'na'})()"),
        'shown': ev("document.querySelectorAll('.fg-card').length"),
        'imgs': ev("(function(){var im=[].slice.call(document.querySelectorAll('.fg-card.bulletin img'));return im.length+' loaded:'+im.filter(function(x){return x.naturalWidth>0}).length})()"),
        'w': ev("(function(){var im=document.querySelector('.fg-card.bulletin img'); return im?Math.round(im.getBoundingClientRect().width)+'px':'-'})()"),
        'src': ev("(function(){var s=document.querySelector('.fg-card.bulletin .am-src');return s?s.textContent.slice(0,150):'none'})()"),
    }
    print(json.dumps(info, ensure_ascii=False), flush=True)
    s = run('Page.captureScreenshot', format='png', captureBeyondViewport=False)
    open(shot, 'wb').write(base64.b64decode(s['data']))

print('ERRORS', len(errors), json.dumps(errors[:6], ensure_ascii=False), flush=True)
p.terminate()
