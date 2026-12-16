#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ينقل نص كروت photos.html لملف JSON ويتحمّل بعد الرسم. Idempotent."""
import io
import json
import os
import re
import sys

PAGE = 'photos.html'
OUT = 'data/photos-text.json'
ATTRS = ('data-txt', 'data-sym', 'data-ctl')
LOADER = ('<script id="pg-text-hydrate">(function(){'
          'var p=null;function load(){if(p)return p;p=fetch("%s?v=1").then(function(r){return r.json();})'
          '.then(function(d){var cs=document.querySelectorAll(".pg-card");'
          'for(var i=0;i<cs.length;i++){var c=cs[i],o=d[c.id];if(!o)continue;'
          'if(o.txt&&!c.hasAttribute("data-txt"))c.setAttribute("data-txt",o.txt);'
          'if(o.sym&&!c.hasAttribute("data-sym"))c.setAttribute("data-sym",o.sym);'
          'if(o.ctl&&!c.hasAttribute("data-ctl"))c.setAttribute("data-ctl",o.ctl);}'
          'var q=document.getElementById("q");if(q&&q.value){q.dispatchEvent(new Event("input"));}'
          '}).catch(function(){});return p;}'
          'if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",function(){setTimeout(load,60);});'
          'else setTimeout(load,60);window.__pgText=load;})();</script>') % OUT


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else '.'
    os.chdir(root)
    if not os.path.exists(PAGE):
        print('no', PAGE); return
    html = io.open(PAGE, encoding='utf-8').read()
    data = json.load(io.open(OUT, encoding='utf-8')) if os.path.exists(OUT) else {}
    removed = 0

    def repl(m):
        nonlocal removed
        tag = m.group(0)
        cid = re.search(r'id="([^"]+)"', tag)
        if not cid:
            return tag
        rec = {}
        for a in ATTRS:
            mm = re.search(a + r'="([^"]*)"', tag, re.S)
            if mm:
                rec[a[5:]] = mm.group(1)
                tag = tag.replace(mm.group(0), '', 1)
                removed += 1
        if rec:
            data[cid.group(1)] = rec
        return re.sub(r'\s+>', '>', tag)

    html = re.sub(r'<article[^>]*class="pg-card"[^>]*>', repl, html, flags=re.S)
    io.open(OUT, 'w', encoding='utf-8').write(json.dumps(data, ensure_ascii=False))
    if 'pg-text-hydrate' not in html:
        cut = html.lower().rfind('</body>')
        html = html[:cut] + LOADER + '\n' + html[cut:]
    io.open(PAGE, 'w', encoding='utf-8').write(html)
    print('attrs moved: %d | cards: %d -> %s' % (removed, len(data), OUT))


if __name__ == '__main__':
    main()
