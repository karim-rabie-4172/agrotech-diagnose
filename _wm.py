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
.wm{font-weight:900;line-height:1;letter-spacing:.02em;font-size:96px;white-space:nowrap;direction:ltr}
.wm b{font-weight:900}
</style>
"""

def page(name, css, body):
    open('_%s.html' % name, 'w', encoding='utf-8').write(HEAD + '<style>' + css + '</style></head><body><div class="stage">' + body + '</div></body></html>')

# V1 plant clipped inside white-stroked letters (current treatment, refined)
page('wm1', """
.wm1 b{background-image:linear-gradient(rgba(255,255,255,.30),rgba(255,255,255,.30)),url('images/heroes/beans.jpg');background-size:230% auto;background-position:34% 46%;-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;color:transparent;
filter:saturate(2.3) contrast(1.5) brightness(1.06);-webkit-text-stroke:1.8px rgba(255,255,255,.98)}
""", '<div class="wm wm1"><b>AGROTECH</b></div>')

# V2 plant replaces the O
page('wm2', """
.wm2{display:flex;align-items:center;gap:2px;color:#fff;text-shadow:0 3px 12px rgba(0,0,0,.75)}
.wm2 .o{width:.74em;height:.74em;border-radius:50%;border:5px solid #fff;background:url('images/heroes/beans.jpg') center/cover no-repeat;display:inline-block;margin:0 .04em;box-shadow:0 4px 14px rgba(0,0,0,.55),inset 0 0 0 2px rgba(255,255,255,.35)}
""", '<div class="wm wm2"><b>AGR</b><span class="o"></span><b>TECH</b></div>')

# V3 plant above the white wordmark + leaf below
page('wm3', """
.wm3w{display:grid;justify-items:center;gap:10px}
.wm3w .cap{width:190px;height:44px;border-radius:999px;background:url('images/heroes/beans.jpg') center 45%/cover no-repeat;border:2px solid rgba(255,255,255,.9);box-shadow:0 6px 18px rgba(0,0,0,.5)}
.wm3w .txt{color:#fff;text-shadow:0 3px 12px rgba(0,0,0,.8)}
.wm3w .leaf{width:320px;height:34px;display:block;margin-top:4px}
.wm3w .leaf path{fill:none;stroke:#eef7b0;stroke-width:2.6;stroke-linecap:round}
""", '<div class="wm3w"><span class="cap"></span><span class="wm wm3w"><b class="txt">AGROTECH</b></span>'
     '<svg class="leaf" viewBox="0 0 210 26"><path d="M8 20c30-12 62-12 97-3 30 8 62 6 97-5"/><path d="M58 15c-2-6 2-10 9-11-1 6-4 10-9 11Z"/><path d="M154 14c2-6-2-10-9-11 1 6 4 10 9 11Z"/><path d="M106 17c-1-4 1-7 6-8-1 4-3 7-6 8Z"/></svg></div>')

# V4 outlined letters, plant showing through
page('wm4', """
.wm4{color:transparent;-webkit-text-fill-color:transparent;-webkit-text-stroke:2.2px #fff;
filter:drop-shadow(0 4px 14px rgba(0,0,0,.6))}
""", '<div class="wm wm4"><b>AGROTECH</b></div>')

srv = subprocess.Popen(['python3', '-m', 'http.server', '8941'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.2)
try:
    for n in ['wm1', 'wm2', 'wm3', 'wm4']:
        subprocess.run(['google-chrome', '--headless=new', '--virtual-time-budget=8000', '--hide-scrollbars',
                        '--window-size=900,300', '--screenshot=/tmp/shots/%s.png' % n,
                        'http://localhost:8941/_%s.html' % n], check=False, capture_output=True)
        print(n, os.path.getsize('/tmp/shots/%s.png' % n))
finally:
    srv.terminate()
