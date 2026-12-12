import io

NEW = '''
def active_rate(a):
    """معدل المادة: من dose لو موجود، وإلا من المادة نفسها (rate/unit)."""
    if not isinstance(a, dict):
        return ''
    d = a.get('dose') if isinstance(a.get('dose'), dict) else {}
    rate = str(d.get('rate') or '').strip()
    unit = str(d.get('unit') or '').strip()
    if not rate:
        rate = str(a.get('rate') or '').strip()
        unit = str(a.get('unit') or '').strip()
    if not rate:
        return ''
    if unit and unit not in rate:
        rate = (rate + ' ' + unit).strip()
    return rate
'''

# ---------- crop builder ----------
p = '_build_crop_page.py'
s = io.open(p, encoding='utf-8').read()
i = s.index('def dose_rate(d):')
j = s.index('def eff_html', i)
s = s[:i] + NEW.strip() + '\n\n\n' + s[j:]
o = """            rt = dose_rate(a.get('dose'))"""
assert s.count(o) == 1
s = s.replace(o, """            rt = active_rate(a)""", 1)
io.open(p, 'w', encoding='utf-8').write(s)
print('crop builder: rate from dose or from the active')

# ---------- library builder ----------
p = '_build_library_diseases.py'
s = io.open(p, encoding='utf-8').read()
i = s.index('def dose_rate(d):')
j = s.index('def efficacy_of', i)
s = s[:i] + NEW.strip() + '\n\n\n' + s[j:]
o = """'a': [{'ar': a['ar'], 'a': a['a'], 'd': dose_rate(a.get('dose'))} for a in _x['actives']]"""
assert s.count(o) == 1
s = s.replace(o, """'a': [{'ar': a['ar'], 'a': a['a'], 'd': active_rate(a)} for a in _x['actives']]""", 1)
# keep rate/unit on the normalised active so active_rate can read them
o = """                         'dose': x.get('dose')})"""
assert s.count(o) == 1
s = s.replace(o, """                         'dose': x.get('dose'),
                         'rate': x.get('rate'), 'unit': x.get('unit')})""", 1)
io.open(p, 'w', encoding='utf-8').write(s)
print('library builder: rate from dose or from the active')

# ---------- crop.html ----------
p = 'crop.html'
s = io.open(p, encoding='utf-8').read()
o = """  function doseRate(d){
    if (!d || typeof d !== 'object') return '';
    var rate = (d.rate==null?'':String(d.rate)).trim(), unit = (d.unit||'').trim();
    if (!rate) return '';
    if (unit && rate.indexOf(unit) === -1) rate = (rate + ' ' + unit).trim();
    return rate;
  }"""
assert s.count(o) == 1
s = s.replace(o, """  function doseRate(a){
    if (!a || typeof a !== 'object') return '';
    var d = (a.dose && typeof a.dose === 'object') ? a.dose : {};
    var rate = (d.rate==null?'':String(d.rate)).trim(), unit = (d.unit||'').trim();
    if (!rate) { rate = (a.rate==null?'':String(a.rate)).trim(); unit = (a.unit||'').trim(); }
    if (!rate) return '';
    if (unit && rate.indexOf(unit) === -1) rate = (rate + ' ' + unit).trim();
    return rate;
  }""", 1)
o = """        return {ar:x.active_ar||'', a:x.active||'', g:(x.group||[]).map(grp).filter(Boolean), c:(x.crops_registered||[]), d:x.dose||null};});"""
assert s.count(o) == 1
s = s.replace(o, """        return {ar:x.active_ar||'', a:x.active||'', g:(x.group||[]).map(grp).filter(Boolean), c:(x.crops_registered||[]), d:x.dose||null, rate:x.rate, unit:x.unit};});""", 1)
o = """      var rt = doseRate(a.d);"""
assert s.count(o) == 1
s = s.replace(o, """      var rt = doseRate(a);""", 1)
io.open(p, 'w', encoding='utf-8').write(s)
print('crop.html: rate from dose or from the active')
