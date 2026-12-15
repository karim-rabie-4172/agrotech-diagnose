# -*- coding: utf-8 -*-
import io, re

CSS = """
/* ---------- weather chip + hamburger ---------- */
.hwx{display:inline-flex;align-items:center;gap:6px;height:36px;padding:0 12px;border-radius:999px;background:#EEF5E6;border:1px solid #DDE8D2;color:#1E4620;font-size:12.5px;font-weight:800;white-space:nowrap;flex:0 0 auto}
.hwx b{font-weight:800}
.hwx svg{width:16px;height:16px;stroke:#E8710A;fill:none;stroke-width:2}
.hmenu{width:38px;height:38px;border-radius:10px;border:1px solid var(--ln);background:#fff;display:flex;align-items:center;justify-content:center;cursor:pointer;flex:0 0 auto;padding:0}
.hmenu:hover{background:#F2F6EE}
.hmenu svg{width:19px;height:19px;stroke:#1E4620;fill:none;stroke-width:2.2;stroke-linecap:round}
.drw{position:fixed;inset:0;z-index:120;display:none}
.drw.open{display:block}
.drw .bg{position:absolute;inset:0;background:rgba(12,26,13,.45)}
.drw .panel{position:absolute;inset-inline-end:0;top:0;height:100%;width:min(330px,88vw);background:#fff;box-shadow:-10px 0 40px rgba(12,26,13,.22);padding:16px 18px 24px;overflow:auto}
.drw .top{display:flex;align-items:center;justify-content:space-between;gap:10px;padding-bottom:12px;border-bottom:1px solid var(--ln)}
.drw .top b{font-size:15px;color:#1E4620;font-weight:800}
.drw .x{width:34px;height:34px;border-radius:50%;border:1px solid var(--ln);background:#fff;display:flex;align-items:center;justify-content:center;cursor:pointer;padding:0}
.drw .x svg{width:16px;height:16px;stroke:#1E4620;fill:none;stroke-width:2.2}
.drw a.lnk{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:11px 2px;border-bottom:1px solid #EEF3E7;font-size:13.5px;font-weight:700;color:#28352B}
.drw a.lnk:hover{color:var(--o)}
.drw a.lnk svg{width:13px;height:13px;stroke:#9DB096;fill:none;stroke-width:2.4}
.drw .grp{font-size:10.5px;font-weight:800;color:#93A98C;letter-spacing:.4px;margin:16px 0 4px}
.drw .wa{margin-top:16px;height:42px;border-radius:999px;background:var(--o);color:#fff;font-size:13px;font-weight:800;display:flex;align-items:center;justify-content:center;gap:8px}
.drw .wa svg{width:16px;height:16px;fill:#fff;stroke:none}
"""

MOBCSS = """@media (max-width:760px){
  .nv{display:none}
  .hwx{height:32px;padding:0 10px;font-size:11.5px;order:5}
  .hmenu{order:6}
}
"""

CHIP = """<span class="hwx" id="hwx" hidden aria-label="درجة الحرارة الآن في الإسكندرية"><svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="4.2"/><path d="M12 2.6v2.2M12 19.2v2.2M2.6 12h2.2M19.2 12h2.2M5.4 5.4l1.6 1.6M17 17l1.6 1.6M18.6 5.4 17 7M7 17l-1.6 1.6"/></svg><b>--</b>°م</span>
  <button class="hmenu" id="hmenu" type="button" aria-label="القائمة" aria-expanded="false"><svg viewBox="0 0 24 24"><path d="M4 7h16M4 12h16M4 17h16"/></svg></button>"""

DRAWER = """<div class="drw" id="drw" role="dialog" aria-modal="true" aria-label="القائمة">
  <div class="bg" data-close></div>
  <div class="panel">
    <div class="top"><b>اجرو تيك جروب</b><button class="x" type="button" data-close aria-label="إغلاق"><svg viewBox="0 0 24 24"><path d="M6 6l12 12M18 6 6 18"/></svg></button></div>
    <a class="lnk" href="index.html">الرئيسية <svg viewBox="0 0 24 24"><path d="m14 6-6 6 6 6"/></svg></a>
    <a class="lnk" href="about.html">من نحن <svg viewBox="0 0 24 24"><path d="m14 6-6 6 6 6"/></svg></a>
    <a class="lnk" href="crops.html">دليل المحاصيل <svg viewBox="0 0 24 24"><path d="m14 6-6 6 6 6"/></svg></a>
    <a class="lnk" href="amrad.html">دليل الأمراض <svg viewBox="0 0 24 24"><path d="m14 6-6 6 6 6"/></svg></a>
    <a class="lnk" href="actives.html">المستحضرات <svg viewBox="0 0 24 24"><path d="m14 6-6 6 6 6"/></svg></a>
    <a class="lnk" href="library.html">المكتبة <svg viewBox="0 0 24 24"><path d="m14 6-6 6 6 6"/></svg></a>
    <div class="grp">أدوات</div>
    <a class="lnk" href="camera.html">شخّص من صورة <svg viewBox="0 0 24 24"><path d="m14 6-6 6 6 6"/></svg></a>
    <a class="lnk" href="search.html">البحث <svg viewBox="0 0 24 24"><path d="m14 6-6 6 6 6"/></svg></a>
    <a class="wa" href="https://wa.me/201101871185"><svg viewBox="0 0 24 24"><path d="M12 2a10 10 0 0 0-8.6 15L2 22l5.2-1.4A10 10 0 1 0 12 2Zm5.2 14.1c-.2.6-1.2 1.2-1.7 1.2-.5.1-1 .1-1.7-.1a12 12 0 0 1-4-2.4 11 11 0 0 1-2.3-3.4c-.2-.6-.3-1.2 0-1.7.2-.4.9-1.2 1.2-1.3.3-.1.7 0 .9.3l.9 1.4c.1.3 0 .5-.1.7l-.5.6c-.1.2-.2.4 0 .7.4.7 1.7 2.1 2.6 2.5.3.1.5.1.7-.1l.6-.6c.2-.2.4-.2.7-.1l1.4.7c.3.2.4.5.3.9Z"/></svg>اطلب استشارة على واتساب</a>
  </div>
</div>
<script>
(function(){
  var d=document.getElementById('drw'),b=document.getElementById('hmenu');
  if(d&&b){
    b.addEventListener('click',function(){d.classList.add('open');b.setAttribute('aria-expanded','true');});
    d.addEventListener('click',function(e){if(e.target.closest('[data-close]')){d.classList.remove('open');b.setAttribute('aria-expanded','false');}});
    document.addEventListener('keydown',function(e){if(e.key==='Escape'){d.classList.remove('open');b.setAttribute('aria-expanded','false');}});
  }
  var w=document.getElementById('hwx');
  if(!w) return;
  var KEY='wx-alx', TTL=15*60*1000;
  function show(t){w.querySelector('b').textContent=Math.round(t);w.hidden=false;}
  try{var c=JSON.parse(sessionStorage.getItem(KEY)||'null');if(c&&(Date.now()-c.t)<TTL&&typeof c.v==='number'){show(c.v);return;}}catch(e){}
  fetch('https://api.open-meteo.com/v1/forecast?latitude=31.2001&longitude=29.9187&current=temperature_2m&timezone=Africa%2FCairo')
    .then(function(r){return r.json();})
    .then(function(j){var v=j&&j.current&&j.current.temperature_2m;if(typeof v!=='number'){w.remove();return;}try{sessionStorage.setItem(KEY,JSON.stringify({v:v,t:Date.now()}));}catch(e){}show(v);})
    .catch(function(){w.remove();});
})();
</script>
"""

for f in ('index.html', 'about-ref.html'):
    s = io.open(f, encoding='utf-8').read()
    if 'hmenu' in s:
        print('already', f)
        continue
    m = re.search(r'(<a class="hgo" href="crops.html">.*?</a>)', s, re.S)
    if not m:
        print('NO HGO', f)
        continue
    s = s[:m.end(1)] + "\n  " + CHIP + s[m.end(1):]
    s = s.replace('</body>', DRAWER + '\n</body>', 1)
    s = s.replace('/* ---------- header ---------- */', CSS + '\n/* ---------- header ---------- */', 1)
    if '</style>' in s:
        s = s.replace('</style>', MOBCSS + '</style>', 1)
    io.open(f, 'w', encoding='utf-8').write(s)
    print('patched', f)

c = io.open('ref-shell.css', encoding='utf-8').read()
if '.hwx{' not in c:
    io.open('ref-shell.css', 'w', encoding='utf-8').write(c + CSS + MOBCSS)
print('css ok')

def fix(t):
    def rep(m):
        a, u = m.group(1), m.group(2)
        if u.startswith(('http', '//', '#', 'mailto:', 'tel:', 'data:', '../')):
            return m.group(0)
        return '%s="../%s"' % (a, u)
    t = re.sub(r'(href|src)="([^"]+)"', rep, t)
    return t.replace('href="../index.html"', 'href="index.html"').replace('href="../about.html"', 'href="about.html"')

io.open('preview/index.html', 'w', encoding='utf-8').write(fix(io.open('index.html', encoding='utf-8').read()))
io.open('preview/about.html', 'w', encoding='utf-8').write(fix(io.open('about-ref.html', encoding='utf-8').read()))
print('preview rebuilt')
