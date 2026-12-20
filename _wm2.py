# -*- coding: utf-8 -*-
import os, subprocess, time

HEAD = """<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8">
<link rel="stylesheet" href="fonts/cairo.css">
<style>
*{box-sizing:border-box}
html,body{margin:0;padding:0;height:100%}
body{display:grid;place-items:center;background:#0a2418;font-family:'Rubik',system-ui,-apple-system,sans-serif}
.stage{position:relative;width:900px;height:300px;display:grid;place-items:center;
 background:linear-gradient(180deg,rgba(4,20,14,.55),rgba(4,20,14,.78)),url('images/heroes/beans.jpg') center/cover no-repeat;overflow:hidden}
.wm{font-weight:900;line-height:1;letter-spacing:.02em;font-size:88px;white-space:nowrap;direction:ltr;position:relative}
.wm b{font-weight:900}
</style>
"""

def page(name, css, body):
    open('_%s.html' % name, 'w', encoding='utf-8').write(HEAD + '<style>' + css + '</style></head><body><div class="stage">' + body + '</div></body></html>')

# V5 word over a soil line with roots below
page('wm5', """
.wm5w{display:grid;justify-items:center;gap:0}
.wm5w .txt{color:#fff;text-shadow:0 3px 12px rgba(0,0,0,.85)}
.wm5w .soil{width:520px;height:2px;background:linear-gradient(90deg,rgba(255,255,255,0),#fff,rgba(255,255,255,0));margin-top:6px}
.wm5w .roots{width:560px;height:74px;display:block;margin-top:-1px}
.wm5w .roots path{fill:none;stroke:rgba(238,247,176,.9);stroke-width:3;stroke-linecap:round}
""", '<div class="wm5w"><span class="wm wm5w"><b class="txt">AGROTECH</b></span><span class="soil"></span>'
     '<svg class="roots" viewBox="0 0 560 74"><path d="M70 4c-6 22-20 36-40 52"/><path d="M70 4c4 20 14 34 30 46"/>'
     '<path d="M70 4v46"/><path d="M196 4c-8 18-22 30-40 40"/><path d="M196 4c6 16 18 28 34 38"/>'
     '<path d="M330 4c-4 24-12 40-24 56"/><path d="M330 4c8 22 20 36 36 48"/><path d="M330 4v52"/>'
     '<path d="M466 4c-6 16-18 26-32 34"/><path d="M466 4c4 18 14 30 26 38"/></svg></div>')

# V6 two-tone split letters white top / green bottom
page('wm6', """
.wm6 b{background:linear-gradient(180deg,#ffffff 0 46%,#3fbf63 46% 100%);-webkit-background-clip:text;background-clip:text;
-webkit-text-fill-color:transparent;color:transparent;-webkit-text-stroke:1.2px rgba(255,255,255,.9);filter:drop-shadow(0 3px 10px rgba(0,0,0,.6))}
""", '<div class="wm wm6"><b>AGROTECH</b></div>')

# V7 leaf badge before the word
page('wm7', """
.wm7w{display:flex;align-items:center;gap:16px;direction:ltr}
.wm7w .badge{width:78px;height:78px;border-radius:50%;border:3px solid #fff;display:grid;place-items:center;background:rgba(255,255,255,.10);box-shadow:0 6px 18px rgba(0,0,0,.5)}
.wm7w .badge svg{width:44px;height:44px}
.wm7w .txt{color:#fff;text-shadow:0 3px 12px rgba(0,0,0,.85)}
""", '<div class="wm7w"><span class="badge"><svg viewBox="0 0 24 24"><path d="M12 21c0-6 3-10 9-11 0 7-4 11-9 11Z" fill="#4cbf6b" stroke="#fff" stroke-width="1.4"/><path d="M12 21C12 15 9 11 3 10c0 7 4 11 9 11Z" fill="#2f9e5f" stroke="#fff" stroke-width="1.4"/></svg></span>'
     '<span class="wm wm7w"><b class="txt">AGROTECH</b></span></div>')

# V8 leaf growing out of the A
page('wm8', """
.wm8 .a{position:relative;display:inline-block}
.wm8 .sprig{position:absolute;left:50%;top:-.46em;transform:translateX(-50%);width:.86em;height:.66em}
.wm8 .sprig path.stem{fill:none;stroke:#eef7b0;stroke-width:2.6;stroke-linecap:round}
.wm8 .sprig path.leaf{fill:#4cbf6b;stroke:#fff;stroke-width:1.2}
.wm8{color:#fff;text-shadow:0 3px 12px rgba(0,0,0,.85)}
""", '<div class="wm wm8"><b><span class="a">A<svg class="sprig" viewBox="0 0 40 32"><path class="stem" d="M20 31V9"/><path class="leaf" d="M20 18c-8 1-12-4-12-10 8-1 12 4 12 10Z"/><path class="leaf" d="M20 13c7 0 10-5 10-10-7 0-10 4-10 10Z"/></svg></span>GROTECH</b></div>')

srv = subprocess.Popen(['python3', '-m', 'http.server', '8955'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.2)
try:
    for n in ['wm5', 'wm6', 'wm7', 'wm8']:
        subprocess.run(['google-chrome', '--headless=new', '--virtual-time-budget=8000', '--hide-scrollbars',
                        '--force-device-scale-factor=1', '--window-size=900,300', '--screenshot=/tmp/shots/%s.png' % n,
                        'http://localhost:8955/_%s.html' % n], check=False, capture_output=True)
        print(n, os.path.getsize('/tmp/shots/%s.png' % n))
finally:
    srv.terminate()
