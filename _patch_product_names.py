import io

# ---------- library builder: product_names in the no-image cards ----------
p = '_build_library_diseases.py'
s = io.open(p, encoding='utf-8').read()
o = """            'why': _why,
        })"""
assert s.count(o) == 1
s = s.replace(o, """            'why': _why,
            'pd': [{'t': str(x.get('product') or '').strip(),
                    'a': str(x.get('active_ar') or x.get('active') or '').strip(),
                    'r': (str(x.get('rate') or '').strip() + ((' ' + str(x.get('unit')).strip()) if x.get('unit') and str(x.get('unit')).strip() not in str(x.get('rate') or '') else '')).strip(),
                    'p': x.get('phi')}
                   for x in (e.get('product_names') or []) if isinstance(x, dict)][:12],
        })""", 1)

o = """  var pr = (d.pr || []).filter(Boolean);"""
assert s.count(o) == 1
s = s.replace(o, """  var pd = (d.pd || []).map(function(x){
    var bits = [];
    if (x.t) bits.push(x.t);
    if (x.a) bits.push(x.a);
    if (x.r) bits.push(x.r);
    if (x.p !== null && x.p !== undefined && x.p !== '' && x.p !== 0 && x.p !== '0') bits.push('فترة أمان ' + x.p + ' أيام');
    return bits.length ? '<span style="display:block;padding:1px 0">• ' + esc(bits.join(' — ')) + '</span>' : '';
  }).join('');
  var pnh = pd ? '<div class="ra"><b style="display:block;margin-bottom:3px">مستحضرات مسجّلة</b>' + pd + '</div>' : '';
  var pr = (d.pr || []).filter(Boolean);""", 1)

o = """    + prh
    + '<p class="src">"""
assert s.count(o) == 1
s = s.replace(o, """    + pnh + prh
    + '<p class="src">""", 1)
io.open(p, 'w', encoding='utf-8').write(s)
print('library: product_names in the no-image card')

# ---------- crop builder: product_names in the no-image fold ----------
p = '_build_crop_page.py'
s = io.open(p, encoding='utf-8').read()
o = """            _sy = re.sub(r'\\s+', ' ', str(e.get('symptoms') or '')).strip()"""
assert s.count(o) == 1
s = s.replace(o, """            _pd = ''
            _pb = []
            for x in (e.get('product_names') or []):
                if not isinstance(x, dict):
                    continue
                _bits = []
                if str(x.get('product') or '').strip():
                    _bits.append(str(x.get('product')).strip())
                if str(x.get('active_ar') or x.get('active') or '').strip():
                    _bits.append(str(x.get('active_ar') or x.get('active')).strip())
                _r = str(x.get('rate') or '').strip()
                _u = str(x.get('unit') or '').strip()
                if _r:
                    _bits.append((_r + ((' ' + _u) if _u and _u not in _r else '')).strip())
                _ph = x.get('phi')
                if _ph not in (None, '', 0, '0'):
                    _bits.append('فترة أمان %s أيام' % _ph)
                if _bits:
                    _pb.append('<span style="display:block;padding:1px 0">• %s</span>' % esc(' — '.join(_bits)))
            if _pb:
                _pd = ('<div style="margin-top:6px;font-size:11.5px;background:#f7f4ec;border:1px solid #e6e0cf;'
                       'border-radius:8px;padding:6px 9px"><b style="display:block;margin-bottom:3px">مستحضرات مسجّلة</b>%s</div>'
                       % ''.join(_pb[:12]))
            _sy = re.sub(r'\\s+', ' ', str(e.get('symptoms') or '')).strip()""", 1)

o = """                             _ac))"""
assert s.count(o) == 1
s = s.replace(o, """                             _ac + _pd))""", 1)
io.open(p, 'w', encoding='utf-8').write(s)
print('crop builder: product_names in the no-image fold')
