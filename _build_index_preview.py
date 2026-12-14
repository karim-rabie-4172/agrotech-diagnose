# -*- coding: utf-8 -*-
import io, re, subprocess, sys
out = sys.argv[1] if len(sys.argv) > 1 else 'preview-index.html'
old = subprocess.run(['git','show','HEAD:index.html'],capture_output=True,text=True).stdout
i = old.find('<title>'); j = old.find('</head>')
head_block = old[i:j]
head_block = re.sub(r'<script>if\("serviceWorker"[\s\S]*?</script>','',head_block)
head_block = re.sub(r'<script src="js/pageface\.js[^"]*"></script>','',head_block)

h = io.open('preview-home-c.html', encoding='utf-8').read()
# keep the variant's <style>, swap only the title + add the site's meta/scripts
old_title = re.search(r'<title>.*?</title>', head_block, re.S).group(0)
metas = head_block.replace(old_title, '')
k = h.find('<title>'); l = h.find('</title>') + len('</title>')
h = h[:k] + old_title + metas + '''<script>if("serviceWorker" in navigator){window.addEventListener("load",function(){navigator.serviceWorker.register("sw.js?v=574").catch(function(){})})}</script>
<script src="js/splash.js?v=567" defer></script>
''' + h[l:]
h = h.replace('<meta name="robots" content="noindex,nofollow">\n','')
h = h.replace('<meta name="robots" content="noindex,nofollow">','')
h = h.replace('اجرو تيك جروب — <b>AgroTech Group</b> · معاينة تصميم، مش الصفحة الرسمية',
              'اجرو تيك جروب — <b>AgroTech Group</b> · مكافحة متكاملة للآفات وإرشاد زراعي')
h = h.replace('<button class="menu" type="button" aria-label="القائمة">',
              '<button class="menu" id="mbtn" type="button" aria-label="القائمة" aria-expanded="false" aria-controls="mnav">')
mnav = '''
<div class="mnav" id="mnav" hidden>
  <a href="amrad.html">أمراض المحاصيل</a>
  <a href="amrad.html?sec=insects">الحشرات والآفات</a>
  <a href="products.html">المستحضرات والمبيدات</a>
  <a href="actives.html">المواد الفعالة</a>
  <a href="crops.html">المحاصيل</a>
  <a href="deficiency.html">نقص العناصر</a>
  <a href="library.html">المكتبة</a>
  <a href="safety.html">السلامة والإسعاف</a>
  <a href="sources.html">المراجع</a>
  <a href="#contact">تواصل معنا</a>
</div>
<script>
(function(){var b=document.getElementById('mbtn'),m=document.getElementById('mnav');
if(!b||!m)return;
b.addEventListener('click',function(){var open=m.hidden;m.hidden=!open;b.setAttribute('aria-expanded',open?'true':'false');});
m.addEventListener('click',function(e){if(e.target.tagName==='A'){m.hidden=true;b.setAttribute('aria-expanded','false');}});
})();
</script>
'''
h = h.replace('<style>','<style>\n.mnav{display:none}\n@media(max-width:900px){.mnav{background:#f7f3e6;border-bottom:1px solid rgba(11,46,34,.12);padding:10px 16px;display:grid;grid-template-columns:1fr 1fr;gap:8px}.mnav[hidden]{display:none}.mnav a{font-size:13px;font-weight:800;color:#20463a;background:#fff;border:1px solid rgba(11,46,34,.12);border-radius:10px;padding:9px 10px}}\n',1)
h = h.replace('</header>','</header>'+mnav,1)
io.open(out,'w',encoding='utf-8').write(h)
print(out, len(h))
