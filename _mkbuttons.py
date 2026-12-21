import re

p = 'crops-pro.html'
s = open(p, encoding='utf-8').read()

rows = re.findall(r'<a class="cp-row" href="([^"]+)">(.*?)</a>', s, re.S)
print('rows found:', len(rows))

def conv(m):
    href, inner = m.group(1), m.group(2)
    chev = ('<span class="cp-chev" aria-hidden="true">'
            '<svg viewBox="0 0 24 24"><path d="M14 5l-7 7 7 7"/></svg></span>')
    return ('<button class="cp-row" type="button" data-href="%s">%s%s</button>'
            % (href, inner, chev))

s2 = re.sub(r'<a class="cp-row" href="([^"]+)">(.*?)</a>', conv, s, flags=re.S)
print('buttons now:', len(re.findall(r'<button class="cp-row"', s2)))

js = ("\n<script>document.addEventListener('click',function(e){"
      "var b=e.target.closest&&e.target.closest('.cp-row[data-href]');"
      "if(b){location.href=b.getAttribute('data-href');}});</script>\n")
if 'cp-row[data-href]' not in s2:
    s2 = s2.replace('</body>', js + '</body>', 1)

open(p, 'w', encoding='utf-8').write(s2)
print('html written', len(s2))

css = """
/* الصفوف كأزرار حقيقية: حدود وحيّز دوس وحالة ضغط وسهم يفتح المحصول */
.cp-page .cp-row{grid-template-columns:auto minmax(0,1fr) auto auto auto!important;
  appearance:none!important;-webkit-appearance:none!important;font:inherit!important;
  width:100%!important;text-align:start!important;cursor:pointer!important;
  min-height:64px!important;border-radius:14px!important;
  transition:background .16s,border-color .16s,transform .12s,box-shadow .16s!important}
.cp-page .cp-row:hover{border-color:rgba(255,255,255,.42)!important;background:rgba(4,20,14,.50)!important;transform:translateY(-1px)}
.cp-page .cp-row:active{background:rgba(4,20,14,.62)!important;border-color:rgba(253,249,210,.65)!important;
  transform:translateY(0) scale(.995);box-shadow:inset 0 2px 10px rgba(0,0,0,.40)!important}
.cp-page .cp-row:focus-visible{outline:2px solid #fdf9d2!important;outline-offset:3px}
.cp-page .cp-chev{width:32px;height:32px;border-radius:50%;display:inline-flex;align-items:center;justify-content:center;
  border:1px solid rgba(255,255,255,.34);background:rgba(255,255,255,.14);color:#fff;flex:none}
.cp-page .cp-chev svg{width:16px;height:16px;stroke:currentColor;fill:none;stroke-width:2.4;stroke-linecap:round;stroke-linejoin:round}
.cp-page .cp-row:hover .cp-chev{background:rgba(255,255,255,.24);border-color:rgba(255,255,255,.55)}
@media(max-width:560px){
  .cp-page .cp-row{min-height:58px!important}
  .cp-page .cp-chev{width:28px;height:28px}
  .cp-page .cp-chev svg{width:14px;height:14px}
}
"""
open('crops-pro.css', 'a', encoding='utf-8').write(css)
print('css appended')
