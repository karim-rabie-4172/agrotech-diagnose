#!/usr/bin/env python3
"""يعيد بناء فهرس المحاصيل: ٤ أزرار تصنيف + شبكة أزرار محاصيل (اسم + عدد المستحضرات)."""
import io, json, os, re

CROPS = json.load(io.open('data/crops.json', encoding='utf-8'))
LIB = json.load(io.open('data/library.json', encoding='utf-8'))
COUNTS = {}
for r in LIB:
    c = r.get('crop')
    if c:
        COUNTS[c] = COUNTS.get(c, 0) + 1

SEC = [('all', 'كل المحاصيل'), ('veg', 'الخضار'), ('field', 'المحاصيل الحقلية'), ('fruit', 'الفاكهة')]


def match_div(s, start):
    i, depth = start, 0
    while True:
        o = s.find('<div', i + 1)
        c = s.find('</div>', i + 1)
        if c == -1:
            return -1
        if o != -1 and o < c:
            depth += 1
            i = o
        else:
            if depth == 0:
                return c + len('</div>')
            depth -= 1
            i = c


def build():
    s = io.open('crops.html', encoding='utf-8').read()

    # 1) شيل قايمة الأكورديون القديمة (h2 + شبكتها) من الملف
    while True:
        g = s.find('<div class="crop-grid acc-list">')
        if g == -1:
            break
        end = match_div(s, g)
        # امتد للخلف لحد الـh2 اللي قبلها
        h = s.rfind('<h2', 0, g)
        start = h if (h != -1 and '</h2>' in s[h:g]) else g
        s = s[:start] + s[end:]

    # 2) شيل سكريبت الأكورديون وأي CSS قديم بيخفيه
    s = re.sub(r'<script src="js/crop-tiles\.js[^"]*"[^>]*></script>\s*', '', s)
    s = re.sub(r'<style>\.library-page \.wrap>h2[^<]*</style>\s*', '', s)
    s = re.sub(r'<style>/\* القايمة الطويلة[^<]*</style>\s*', '', s)

    # 2.5) شيل أي بلوك أزرار/شبكة قديم قبل ما نحط الجديد
    while True:
        a = s.find('<div class="crops-bar"')
        if a == -1:
            break
        h = s.find('</p>', s.find('crops-hint', a))
        end = (h + 4) if h != -1 else s.find('</div>', a) + 6
        s = s[:a] + s[end:]

    # 3) الأزرار + الشبكة
    tiles = []
    for cat, label in SEC[1:]:
        for c in CROPS:
            if c.get('section') != cat:
                continue
            f = 'crop-%s.html' % c['key']
            if not os.path.exists(f):
                continue
            n = COUNTS.get(c['name'], 0)
            tiles.append((cat, f, c['name'], n))
    catorder = {'veg': 0, 'field': 1, 'fruit': 2}
    tiles = sorted(tiles, key=lambda t: (catorder.get(t[0], 9), -t[3], t[2]))
    grid = ''.join('<a class="tile" data-cat="%s" href="%s" hidden><b>%s</b><span>%s</span></a>'
                   % (cat, f, name, ('%d مستحضر' % n) if n else 'ملف المحصول') for cat, f, name, n in tiles)
    bar = ''.join('<button type="button" class="tbtn%s" data-cat="%s" aria-pressed="%s">%s</button>'
                  % ('', cat, 'false', label) for cat, label in SEC)

    block = ('<div class="crops-bar" role="tablist" aria-label="تصفية المحاصيل">%s</div>'
             '<div class="crops-grid" id="crops-grid">%s</div>'
             '<p class="crops-hint" id="crops-hint">اختار تصنيف من الأزرار فوق عشان تشوف محاصيله.</p>' % (bar, grid))

    anchor = '<section class="library-page"><div class="wrap">'
    i = s.find(anchor)
    assert i != -1
    s = s[:i + len(anchor)] + block + s[i + len(anchor):]

    cssjs = '''
<style>
.crops-bar{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:12px 0 14px}
@media(min-width:700px){.crops-bar{grid-template-columns:repeat(4,1fr)}}
.tbtn{min-height:48px;border:1.5px solid #dcd7c6;background:#fff;color:#0b2e22;font-family:inherit;font-size:14px;
  font-weight:900;border-radius:14px;padding:10px 8px;cursor:pointer;line-height:1.3}
.tbtn.is-on{background:#0b2e22;border-color:#0b2e22;color:#f4e4b6}
.crops-grid{display:grid;grid-template-columns:1fr 1fr;gap:9px;margin:0 0 18px}
@media(min-width:700px){.crops-grid{grid-template-columns:repeat(3,1fr)}}
@media(min-width:980px){.crops-grid{grid-template-columns:repeat(4,1fr)}}
.tile{display:flex;flex-direction:column;justify-content:center;gap:2px;min-height:64px;padding:11px 12px;border-radius:14px;
  background:#0b2e22;color:#fff;text-decoration:none;border:1px solid #1d5540;box-shadow:0 3px 10px rgba(11,46,34,.14)}
.tile b{font-size:15px;font-weight:900;line-height:1.35}
.tile span{font-size:11.5px;color:#c8a24a;font-weight:800}
.tile:active{transform:scale(.985)}
.tile[hidden]{display:none!important}
.crops-hint{margin:0 0 18px;color:#6b7a70;font-size:13px;font-weight:700;text-align:center}
</style>
<script>
(function(){
  var bar=document.querySelector('.crops-bar'); if(!bar) return;
  var tiles=[].slice.call(document.querySelectorAll('.tile'));
  bar.addEventListener('click',function(e){
    var b=e.target.closest('.tbtn'); if(!b) return;
    var cat=b.getAttribute('data-cat');
    [].slice.call(bar.querySelectorAll('.tbtn')).forEach(function(x){
      var on=(x===b); x.classList.toggle('is-on',on); x.setAttribute('aria-pressed',on?'true':'false');
    });
    tiles.forEach(function(t){ t.hidden = (cat!=='all' && t.getAttribute('data-cat')!==cat); });
    var hint=document.getElementById('crops-hint'); if(hint) hint.hidden=true;
  });
})();
</script>
'''
    s = s.replace('</body>', cssjs + '\n</body>', 1)
    io.open('crops.html', 'w', encoding='utf-8').write(s)
    print('tiles', len(tiles), '| acc-row left', s.count('acc-row'), '| bytes', len(s))


if __name__ == '__main__':
    build()
