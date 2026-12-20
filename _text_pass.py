import re,glob
CSS = """<style id="fx-text-pass">
.gal-card{background:rgba(0,0,0,.34)!important;border:1px solid rgba(255,255,255,.22)!important;color:#fff!important}
.gal-card b,.gal-card span,.gal-card .t,.gal-card .t b,.gal-card .t span{color:#fff!important}
.gal-chip{background:rgba(0,0,0,.30)!important;border:1px solid rgba(255,255,255,.28)!important;color:#fff!important}
.gal-chip i{color:rgba(255,255,255,.85)!important}
.gal-chip.on{background:rgba(255,255,255,.94)!important;border-color:#fff!important;color:#0b2e22!important}
.gal-chip.on i{color:#20463a!important}
#g-count{color:#fff!important}
#g-q{background:rgba(0,0,0,.32)!important;border-color:rgba(255,255,255,.35)!important;color:#fff!important}
#g-q::placeholder{color:rgba(255,255,255,.88)!important}
.pl{background:rgba(0,0,0,.30)!important;border-color:rgba(255,255,255,.28)!important;color:#fff!important}
.pl.on{background:rgba(255,255,255,.94)!important;border-color:#fff!important;color:#0b2e22!important}
.ct-t i,.ct-sum i,.ct-t span i{color:#fff!important}
select{background:rgba(0,0,0,.34)!important;color:#fff!important;border-color:rgba(255,255,255,.30)!important}
option{background:#0b2e22!important;color:#fff!important}
a[style*="F4E4B6"],a[style*="f4e4b6"]{color:#0B2E22!important}
.tabs a,.tabs button,.gal-tabs a,.gal-tabs button{background:rgba(0,0,0,.32)!important;color:#fff!important;border:1px solid rgba(255,255,255,.25)!important}
</style>
"""
n=0
for f in glob.glob('*.html'):
    s=open(f,encoding='utf-8').read()
    s=re.sub(r'<style id="fx-text-pass">.*?</style>\n?','',s,flags=re.S)
    if '</body>' in s:
        s=s.replace('</body>',CSS+'</body>',1); n+=1
    else:
        s=s+CSS; n+=1
    open(f,'w',encoding='utf-8').write(s)
print('patched',n)
