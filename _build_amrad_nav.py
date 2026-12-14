# -*- coding: utf-8 -*-
"""يبني بيانات التنقّل (٥ مستويات) ويحقن مكوّن التنقّل في amrad.html."""
import io, json, os, collections

ROOT = os.path.dirname(os.path.abspath(__file__))
SEC_ORDER = ['fungal', 'bacterial', 'viral', 'nematode', 'insects', 'other', 'deficiency']
TYPE_TITLE = {'fungal': 'أمراض فطرية', 'bacterial': 'أمراض بكتيرية', 'viral': 'أمراض فيروسية',
              'nematode': 'نيماتودا', 'insects': 'حشرات وأكاروس', 'other': 'مشاكل أخرى',
              'deficiency': 'نقص عناصر'}
CITRUS = {'citrus', 'orange', 'lemon', 'mandarin', 'grapefruit', 'lime', 'tangerine', 'kumquat', 'baladi-lemon'}

def build_data():
    crops = json.load(io.open(os.path.join(ROOT, 'data/crops.json'), encoding='utf-8'))
    d = json.load(io.open(os.path.join(ROOT, 'data/amrad.json'), encoding='utf-8'))
    bycrop = collections.defaultdict(list)
    for s in d['sections']:
        for c in s['cards']:
            bycrop[c['crop']].append(c)
    groups = collections.OrderedDict([('fruit', 'فاكهة'), ('veg', 'خضار'), ('citrus', 'موالح'), ('field', 'محاصيل حقلية')])
    out = collections.OrderedDict((g, []) for g in groups)
    for cr in crops:
        sec = cr.get('section')
        g = 'citrus' if cr['key'] in CITRUS else sec
        if g not in out:
            g = 'field'
        cards = bycrop.get(cr['name'], [])
        types = []
        for s in SEC_ORDER:
            group = [c for c in cards if c.get('sec') == s]
            if not group:
                continue
            items = [{'n': c['name'], 'a': 'c-%s-%d' % (s, i)} for i, c in enumerate(group)]
            types.append({'sec': s, 'title': TYPE_TITLE[s], 'items': items})
        if not types:
            continue
        out[g].append({'key': cr['key'], 'ar': cr['name'], 'n': len(cards), 'types': types})
    data = {'groups': [{'key': g, 'title': t, 'crops': out[g]} for g, t in groups.items() if out[g]]}
    json.dump(data, io.open(os.path.join(ROOT, 'data/amrad-nav.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, separators=(',', ':'))
    return sum(len(c['types']) for g in data['groups'] for c in g['crops'])

CSS = """
#am-nav{margin:14px 0 26px;font-family:inherit}
#am-nav .nv-crumbs{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:0 0 12px;font-size:13px;font-weight:800;color:#4a5b53}
#am-nav .nv-crumbs button{border:0;background:#eef3ee;color:#14503a;font:inherit;font-weight:900;border-radius:999px;padding:5px 12px;cursor:pointer}
#am-nav .nv-crumbs span.sep{color:#9aa8a1}
#am-nav .nv-back{display:inline-flex;align-items:center;gap:6px;border:1.5px solid #dcd7c6;background:#fff;color:#0b2e22;font:inherit;font-weight:900;border-radius:12px;padding:8px 14px;cursor:pointer;margin:0 0 12px}
#am-nav .nv-title{font-size:16px;font-weight:900;color:#0b2e22;margin:0 0 10px;white-space:normal;overflow-wrap:anywhere;line-height:1.4}
#am-nav .nv-grid{display:grid;gap:10px}
#am-nav .nv-grid.g1{grid-template-columns:repeat(2,minmax(0,1fr))}
#am-nav .nv-grid.g2{grid-template-columns:repeat(2,minmax(0,1fr))}
#am-nav .nv-grid.g3{grid-template-columns:repeat(3,minmax(0,1fr))}
#am-nav .nv-grid.g4{grid-template-columns:1fr}
#am-nav .nv-b{display:flex;align-items:center;justify-content:space-between;gap:8px;min-height:56px;border:1.5px solid #dcd7c6;background:#fff;border-radius:14px;padding:10px 12px;font:inherit;font-size:14px;font-weight:900;color:#0b2e22;cursor:pointer;text-align:right;box-shadow:0 1px 2px rgba(11,46,34,.06)}
#am-nav .nv-b:active{transform:scale(.99)}
#am-nav .nv-b .nm{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis}
#am-nav .nv-b .ct{font-size:12px;font-weight:800;color:#4a5b53;background:#f2f4ee;border-radius:999px;padding:2px 8px;flex:0 0 auto}
#am-nav .nv-b.big{flex-direction:column;align-items:flex-start;justify-content:center;min-height:88px;font-size:16px}
#am-nav .nv-b.big .ct{align-self:flex-end}
#am-nav .nv-b.dz{justify-content:flex-start}
#am-nav .nv-note{font-size:12.5px;color:#6b7a72;font-weight:800;margin:10px 0 0}
@media(max-width:400px){#am-nav .nv-grid.g3{grid-template-columns:repeat(2,minmax(0,1fr))}}
"""

JS = r"""
(function(){
  var box=document.getElementById('am-nav'); if(!box) return;
  var state={g:null,c:null,t:null};
  function el(t,c,x){var e=document.createElement(t);if(c)e.className=c;if(x!=null)e.innerHTML=x;return e;}
  function render(){
    box.innerHTML='';
    var g=state.g?DATA.groups.filter(function(x){return x.key===state.g})[0]:null;
    var c=g&&state.c?g.crops.filter(function(x){return x.key===state.c})[0]:null;
    var t=c&&state.t?c.types.filter(function(x){return x.sec===state.t})[0]:null;
    var crumbs=el('div','nv-crumbs');
    function crumb(label,fn,active){
      if(active){crumbs.appendChild(el('b',null,label));}
      else{var b=el('button',null,label);b.onclick=fn;crumbs.appendChild(b);}
    }
    crumb('كل المحاصيل',function(){state.g=state.c=state.t=null;render();},!g);
    if(g){crumbs.appendChild(el('span','sep','‹'));crumb(g.title,function(){state.c=state.t=null;render();},!c);}
    if(c){crumbs.appendChild(el('span','sep','‹'));crumb(c.ar,function(){state.t=null;render();},!t);}
    if(t){crumbs.appendChild(el('span','sep','‹'));crumb(t.title,function(){render();},true);}
    box.appendChild(crumbs);
    if(g){
      var back=el('button','nv-back','→ رجوع');
      back.onclick=function(){ if(t){state.t=null;} else if(c){state.c=null;} else {state.g=null;} render(); };
      box.appendChild(back);
    }
    var h=el('h3','nv-title');
    h.textContent = !g ? 'اختار القسم' : !c ? 'اختار المحصول — ' + g.title : !t ? 'اختار نوع المشكلة — ' + c.ar : 'اختار المرض — ' + t.title;
    box.appendChild(h);
    var grid=el('div','nv-grid');
    if(!g){
      grid.className='nv-grid g1';
      DATA.groups.forEach(function(gr){
        var n=gr.crops.length, m=gr.crops.reduce(function(a,x){return a+x.n;},0);
        var b=el('button','nv-b big','<span class="nm">'+gr.title+'</span><span class="ct">'+n+' محصول</span><span class="ct">'+m+' كارت</span>');
        b.onclick=function(){state.g=gr.key;render();};grid.appendChild(b);
      });
    } else if(!c){
      grid.className='nv-grid g2';
      g.crops.forEach(function(cr){
        var b=el('button','nv-b','<span class="nm">'+cr.ar+'</span><span class="ct">'+cr.n+'</span>');
        b.onclick=function(){state.c=cr.key;render();};grid.appendChild(b);
      });
    } else if(!t){
      grid.className='nv-grid g3';
      c.types.forEach(function(ty){
        var b=el('button','nv-b','<span class="nm">'+ty.title+'</span><span class="ct">'+ty.items.length+'</span>');
        b.onclick=function(){state.t=ty.sec;render();};grid.appendChild(b);
      });
    } else {
      grid.className='nv-grid g4';
      t.items.forEach(function(it){
        var b=el('button','nv-b dz','<span class="nm">'+it.n+'</span>');
        b.onclick=function(){location.href='crop-'+c.key+'.html#'+it.a;};
        grid.appendChild(b);
      });
    }
    box.appendChild(grid);
    if(!g) box.appendChild(el('p','nv-note','المستوى الأول: القسم. بعد كده المحصول، نوع المشكلة، اسم المرض، والكارت.'));
  }
  var DATA=null;
  fetch('data/amrad-nav.json?v=1').then(function(r){return r.json();}).then(function(d){DATA=d;render();})
    .catch(function(){box.innerHTML='<p class="nv-note">تعذّر تحميل بيانات التنقّل.</p>';});
})();
"""

def patch_html(n):
    p = os.path.join(ROOT, 'amrad.html')
    h = io.open(p, encoding='utf-8').read()
    start = h.find('<div id="am-pick">')
    if start < 0:
        print('pick block not found (already patched?)'); return False
    i = start; depth = 0
    while True:
        nd = h.find('<div', i + 1); nc = h.find('</div>', i + 1)
        if nc < 0: break
        if 0 <= nd < nc:
            depth += 1; i = nd
        else:
            if depth == 0:
                end = nc + len('</div>'); break
            depth -= 1; i = nc
    nav = '<div id="am-nav"></div>'
    h = h[:start] + nav + h[end:]
    if 'id="am-nav-css"' not in h:
        h = h.replace('</head>', '<style id="am-nav-css">%s</style>\n</head>' % CSS, 1)
        h = h.replace('</body>', '<script id="am-nav-js">%s</script>\n</body>' % JS, 1)
    io.open(p, 'w', encoding='utf-8').write(h)
    print('amrad.html patched, types:', n)
    return True

if __name__ == '__main__':
    n = build_data()
    patch_html(n)
