import io

NEW = '''
def dose_rate(d):
    """نص المعدل بس (من غير مستحضر ولا فترة أمان ولا محاصيل)."""
    if not isinstance(d, dict):
        return ''
    rate = str(d.get('rate') or '').strip()
    if not rate:
        return ''
    unit = str(d.get('unit') or '').strip()
    if unit and unit not in rate:
        rate = (rate + ' ' + unit).strip()
    return rate
'''

# ---------- crop builder ----------
p = '_build_crop_page.py'
s = io.open(p, encoding='utf-8').read()
i = s.index('def dose_line(d):')
j = s.index('def eff_html', i)
s = s[:i] + NEW.strip() + '\n\n\n' + s[j:]
old_block = """        head = '<b style="display:block;font-size:11.5px;margin-bottom:3px">%s</b>' % esc(ef['title'])
        rows = []
        for a in ef['actives']:
            bits = []
            if a['ar']:
                bits.append(a['ar'] + ((' (%s)' % a['a']) if a['a'] else ''))
            elif a['a']:
                bits.append(a['a'])
            if a['g']:
                bits.append(' · '.join(a['g']))
            if a['c']:
                bits.append('مسجّلة على: ' + '، '.join(a['c'][:6]))
            if bits:
                rows.append('<span style="display:block;padding:2px 0">• %s</span>' % esc(' — '.join(bits)))
            _dl = dose_line(a.get('dose'))
            if _dl:
                rows.append('<span style="display:block;padding:0 0 3px 10px;font-size:10.8px;opacity:.9">%s</span>' % esc(_dl))"""
assert s.count(old_block) == 1
new_block = """        head = '<b style="display:block;font-size:11.5px;margin-bottom:3px">%s</b>' % esc(ef['title'])
        rows = []
        for a in ef['actives']:
            nm = (a['ar'] + ((' (%s)' % a['a']) if a['a'] else '')) if a['ar'] else a['a']
            rt = dose_rate(a.get('dose'))
            line = (nm + (' — ' + rt if rt else '')) if nm else rt
            if line:
                rows.append('<span style="display:block;padding:2px 0">• %s</span>' % esc(line))"""
s = s.replace(old_block, new_block, 1)
io.open(p, 'w', encoding='utf-8').write(s)
print('crop builder simplified')

# ---------- library builder ----------
p = '_build_library_diseases.py'
s = io.open(p, encoding='utf-8').read()
i = s.index('def dose_line(d):')
j = s.index('def efficacy_of', i)
s = s[:i] + NEW.strip() + '\n\n\n' + s[j:]
o = """'a': [{'ar': a['ar'], 'a': a['a'], 'g': a['g'], 'c': a['c'][:4], 'd': dose_line(a.get('dose'))} for a in _x['actives']]"""
assert s.count(o) == 1
s = s.replace(o, """'a': [{'ar': a['ar'], 'a': a['a'], 'd': dose_rate(a.get('dose'))} for a in _x['actives']]""", 1)
old_js = """    var rows = (d.ef.a || []).map(function(a){
      var bits = [];
      if (a.ar) bits.push(a.ar + (a.a ? ' (' + a.a + ')' : ''));
      else if (a.a) bits.push(a.a);
      if (a.g && a.g.length) bits.push(a.g.join(' · '));
      if (a.c && a.c.length) bits.push('مسجّلة على: ' + a.c.join('، '));
      return '<span style="display:block;padding:1px 0">• ' + esc(bits.join(' — ')) + '</span>'
        + (a.d ? '<span style="display:block;padding:0 0 3px 10px;font-size:10.5px;opacity:.9">' + esc(a.d) + '</span>' : '');
    }).join('');"""
assert s.count(old_js) == 1
new_js = """    var rows = (d.ef.a || []).map(function(a){
      var nm = a.ar ? (a.ar + (a.a ? ' (' + a.a + ')' : '')) : (a.a || '');
      var line = nm ? (nm + (a.d ? ' — ' + a.d : '')) : (a.d || '');
      return line ? '<span style="display:block;padding:1px 0">• ' + esc(line) + '</span>' : '';
    }).join('');"""
s = s.replace(old_js, new_js, 1)
io.open(p, 'w', encoding='utf-8').write(s)
print('library simplified')

# ---------- crop.html ----------
p = 'crop.html'
s = io.open(p, encoding='utf-8').read()
o = """    var body = acts.map(function(a){
      var bits = [];
      if (a.ar) bits.push(a.ar + (a.a ? ' ('+a.a+')' : ''));
      else if (a.a) bits.push(a.a);
      if (a.g && a.g.length) bits.push(a.g.join(' · '));
      if (a.c && a.c.length) bits.push('مسجّلة على: ' + a.c.join('، '));
      var dl = doseText(a.d);
      return '<li style="margin:0 0 4px">'+esc(bits.join(' — '))
        + (dl ? '<span style="display:block;font-size:11px;opacity:.9;padding-top:2px">'+esc(dl)+'</span>' : '')
        + '</li>';
    }).join('');"""
assert s.count(o) == 1
new = """    var body = acts.map(function(a){
      var nm = a.ar ? (a.ar + (a.a ? ' ('+a.a+')' : '')) : (a.a || '');
      var rt = doseRate(a.d);
      var line = nm ? (nm + (rt ? ' — ' + rt : '')) : rt;
      return line ? '<li style="margin:0 0 4px">'+esc(line)+'</li>' : '';
    }).join('');"""
s = s.replace(o, new, 1)
o = """  function doseText(d){
    if (!d || typeof d !== 'object') return '';
    var rate = (d.rate==null?'':String(d.rate)).trim(), unit = (d.unit||'').trim(), prod = (d.product||'').trim();
    if (!rate) return '';
    if (unit && rate.indexOf(unit) === -1) rate = (rate + ' ' + unit).trim();
    var line = rate;
    if (prod) line += ' ('+prod+')';
    if (d.phi != null && d.phi !== '' && d.phi !== 0 && d.phi !== '0') line += ' — فترة أمان '+d.phi+' أيام';
    var reg = Array.isArray(d.registered_on) ? d.registered_on.filter(function(x){return x && String(x).trim();})
              : String(d.registered_on||'').split('،').map(function(x){return x.trim()}).filter(Boolean);
    if (reg.length) line += ' — مسجل على: ' + reg.join('، ');
    return 'المعدل المسجل: ' + line;
  }"""
assert s.count(o) == 1
s = s.replace(o, """  function doseRate(d){
    if (!d || typeof d !== 'object') return '';
    var rate = (d.rate==null?'':String(d.rate)).trim(), unit = (d.unit||'').trim();
    if (!rate) return '';
    if (unit && rate.indexOf(unit) === -1) rate = (rate + ' ' + unit).trim();
    return rate;
  }""", 1)
io.open(p, 'w', encoding='utf-8').write(s)
print('crop.html simplified')
