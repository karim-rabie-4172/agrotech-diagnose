#!/usr/bin/env python3
"""Add library search + WhatsApp share buttons to the Agro Tech site.

Usage: python3 feature_build.py [--apply]
"""
import os, re, sys
from urllib.parse import quote

REPO = os.environ.get("AGROTECH_REPO", "/downloads/agrotech-repo")
LIB = os.path.join(REPO, "library.html")
BASE = "https://karim-rabie-4172.github.io/agrotech-diagnose/"

WA_ICON = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.297-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.05-.52-.099-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.872.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347M12.05 21.785h-.004a9.87 9.87 0 0 1-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 0 1-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 0 1 2.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0 0 12.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 0 0 5.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 0 0-3.48-8.413"/></svg>')

SEARCH_HTML = '''    <div class="lib-search" id="lib-search">
      <div class="lib-search-inner">
        <svg class="lib-search-ico" viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>
        <input id="lib-q" type="search" inputmode="search" autocomplete="off" spellcheck="false"
               placeholder="دوّر على مرض أو حشرة أو مادة فعالة أو محصول" aria-label="بحث في المكتبة">
        <button id="lib-q-clear" type="button" aria-label="مسح البحث" hidden>&times;</button>
      </div>
      <p class="lib-search-status" id="lib-q-status" hidden></p>
    </div>
'''

SEARCH_JS = '''<script>
(function(){
  var q=document.getElementById('lib-q');
  if(!q) return;
  var st=document.getElementById('lib-q-status'), cl=document.getElementById('lib-q-clear');
  var wrap=document.querySelector('.library-page .wrap');
  var cards=[].slice.call(document.querySelectorAll('.lib-card'));
  var secs=[], cur=null;
  [].forEach.call(wrap.children,function(el){
    if(el.classList.contains('group-head')){ cur={head:el,idx:null,grid:null}; secs.push(cur); }
    else if(cur){
      if(el.classList.contains('group-index')) cur.idx=el;
      if(el.classList.contains('lib-grid')) cur.grid=el;
    }
  });
  function norm(s){
    return (s||'').toString()
      .replace(/[\\u064B-\\u0652\\u0670\\u0640]/g,'')
      .replace(/[\\u0623\\u0625\\u0622\\u0671]/g,'\\u0627')
      .replace(/\\u0649/g,'\\u064A')
      .replace(/\\u0629/g,'\\u0647')
      .replace(/\\u0624/g,'\\u0648')
      .replace(/\\u0626/g,'\\u064A')
      .replace(/\\s+/g,' ')
      .toLowerCase().trim();
  }
  cards.forEach(function(c){ c.__t=norm(c.textContent); });
  fetch('data/pesticides.json').then(function(r){return r.json()}).then(function(rows){
    var byFile={};
    rows.forEach(function(r){
      var k='pdf/'+r.file;
      byFile[k]=(byFile[k]||'')+' '+norm([r.crop,r.disease,(r.actives||[]).join(' ')].join(' '));
    });
    cards.forEach(function(c){
      var a=c.querySelector('a.card-open'); if(!a) return;
      var extra=byFile[a.getAttribute('href')];
      if(extra) c.__t=c.__t+' '+extra;
    });
    if(q.value.trim()) apply();
  }).catch(function(){});
  function apply(){
    var raw=q.value.trim(), toks=norm(raw).split(' ').filter(Boolean);
    cl.hidden=!raw;
    if(!toks.length){
      cards.forEach(function(c){c.hidden=false});
      secs.forEach(function(s){ s.head.hidden=false; if(s.idx)s.idx.hidden=false; if(s.grid)s.grid.hidden=false; });
      st.hidden=true; st.textContent='';
      return;
    }
    var n=0;
    cards.forEach(function(c){
      var hit=toks.every(function(t){ return c.__t.indexOf(t)>-1; });
      c.hidden=!hit; if(hit) n++;
    });
    secs.forEach(function(s){
      var any=false;
      if(s.grid){ [].forEach.call(s.grid.children,function(c){ if(!c.hidden) any=true; }); s.grid.hidden=!any; }
      s.head.hidden=!any;
      if(s.idx) s.idx.hidden=true;
    });
    st.hidden=false;
    st.textContent = n ? ('نتائج البحث: '+n+' ملف') : 'مفيش نتائج. جرّب كلمة تانية أو امسح البحث.';
  }
  q.addEventListener('input',apply);
  q.addEventListener('keydown',function(e){ if(e.key==='Escape'){ q.value=''; apply(); } });
  cl.addEventListener('click',function(){ q.value=''; apply(); q.focus(); });
})();
</script>
'''

CSS = '''
  /* ---------- library search ---------- */
  .lib-search{position:sticky;top:64px;z-index:30;background:var(--cream);padding:14px 0 10px;margin:-14px 0 4px;border-bottom:1px solid rgba(11,46,34,.08)}
  .lib-search-inner{display:flex;align-items:center;gap:10px;background:#fff;border:1.5px solid rgba(18,80,58,.22);border-radius:999px;padding:10px 16px;box-shadow:0 10px 26px -24px rgba(11,46,34,.8)}
  .lib-search-inner:focus-within{border-color:var(--green-500);box-shadow:0 0 0 4px rgba(47,143,99,.12)}
  .lib-search-ico{width:19px;height:19px;flex:0 0 auto;stroke:var(--green-700);fill:none;stroke-width:1.9;stroke-linecap:round}
  #lib-q{flex:1;min-width:0;border:0;outline:0;background:transparent;font:inherit;font-size:15px;color:var(--ink);padding:2px 0}
  #lib-q::placeholder{color:#8a9a91}
  #lib-q::-webkit-search-cancel-button{display:none}
  #lib-q-clear{flex:0 0 auto;width:26px;height:26px;border-radius:50%;border:0;background:#eef4ef;color:var(--green-700);font-size:17px;line-height:1;cursor:pointer;display:grid;place-items:center}
  .lib-search-status{margin:8px 4px 0;font-size:13px;font-weight:700;color:var(--green-700)}

  /* ---------- whatsapp share ---------- */
  .card-actions .wa{display:inline-flex;align-items:center;gap:7px;padding:9px 14px;border-radius:999px;font-size:13px;font-weight:700;color:#1b7a4b;background:#eaf7ef;border:1.5px solid rgba(37,211,102,.5);transition:transform .2s,box-shadow .2s}
  .card-actions .wa svg{width:15px;height:15px;fill:currentColor;stroke:none}
  .card-actions .wa:hover{transform:translateY(-2px);box-shadow:0 12px 24px -16px rgba(11,46,34,.6)}
  @media (max-width:620px){ .lib-search{top:58px} .card-actions{gap:8px} }
'''


def share_href(title, pdf):
    msg = f"{title}\n{BASE}{pdf}\n— مكتبة أجرو تيك للتنمية الزراعية"
    return "https://wa.me/?text=" + quote(msg, safe="")


def main():
    apply = "--apply" in sys.argv
    html = open(LIB, encoding="utf-8").read()
    orig = html
    added = 0

    # 1) share button inside every card-actions
    card_re = re.compile(r'(<div class="lib-card" id="[^"]+">.*?\n      </div>\n)', re.S)
    out, last = [], 0
    for m in card_re.finditer(html):
        block = m.group(1)
        if 'class="wa"' in block:
            continue
        h3 = re.search(r"<h3>(.*?)</h3>", block, re.S)
        href = re.search(r'<a class="card-open" href="([^"]+)"', block)
        if not h3 or not href:
            continue
        title = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", h3.group(1))).strip()
        wa = ('<a class="wa" href="%s" target="_blank" rel="noopener" aria-label="مشاركة على واتساب">%s<span>مشاركة</span></a>'
              % (share_href(title, href.group(1)), WA_ICON))
        # insert before the card-actions closing </div> (second-to-last </div> in the block)
        close = block.rfind("</div>")            # closes .lib-card
        actions_close = block.rfind("</div>", 0, close)
        newblock = block[:actions_close] + wa + block[actions_close:]
        out.append(html[last:m.start(1)])
        out.append(newblock)
        last = m.end(1)
        added += 1
    if added:
        out.append(html[last:])
        html = "".join(out)

    # 2) search box
    search_added = False
    if 'id="lib-search"' not in html:
        anchor = '<section class="library-page">\n  <div class="wrap">\n'
        if anchor not in html:
            print("FAIL: library-page anchor not found")
            return 1
        html = html.replace(anchor, anchor + SEARCH_HTML, 1)
        search_added = True

    # 3) search script
    js_added = False
    if 'id="lib-q"' in html and "c.__t" not in html:
        html = html.replace("</body>", SEARCH_JS + "</body>", 1)
        js_added = True

    print(f"share buttons added: {added}")
    print(f"search box added: {search_added}  search script added: {js_added}")
    print(f"library.html changed: {html != orig}")

    if apply:
        open(LIB, "w", encoding="utf-8").write(html)
        print("wrote library.html")
    return 0


if __name__ == "__main__":
    sys.exit(main())
