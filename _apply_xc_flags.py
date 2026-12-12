import io, json, csv

rows = list(csv.DictReader(io.open('/downloads/cross-crop-audit.csv', encoding='utf-8-sig')))
flags = {}
for r in rows:
    parts = r['reason'].split(' | ')
    kinds = set(p.split(':')[0] for p in parts)
    if ('اسم الملف فيه' in kinds) or ('الكريدت/الكابشن بيذكر' in kinds):
        flags['%s|%s' % (r['crop_key'], r['entry_id'])] = r['reason']

json.dump(flags, io.open('data/hidden-crosscrop.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('hidden flags written:', len(flags))

# ---- patch builders to skip flagged entries ----
LOADER = '''
try:
    HIDDEN_XC = json.load(io.open('data/hidden-crosscrop.json', encoding='utf-8'))
except Exception:
    HIDDEN_XC = {}
'''

p = '_build_library_diseases.py'
s = io.open(p, encoding='utf-8').read()
if 'HIDDEN_XC' not in s:
    a = "MINW = 700\n"
    assert s.count(a) == 1
    s = s.replace(a, a + LOADER, 1)
    o = """        if not ok_img(img):
            continue
        if not (flat(e.get('control')).strip() or flat(e.get('control_extra')).strip()):
            continue"""
    assert s.count(o) == 1
    s = s.replace(o, """        if not ok_img(img):
            continue
        if ('%s|%s' % (key, (e.get('id') or '').strip())) in HIDDEN_XC:
            continue
        if not (flat(e.get('control')).strip() or flat(e.get('control_extra')).strip()):
            continue""", 1)
    io.open(p, 'w', encoding='utf-8').write(s)
    print('library builder skips cross-crop flagged entries')

p = '_build_crop_page.py'
s = io.open(p, encoding='utf-8').read()
if 'HIDDEN_XC' not in s:
    a = "MINW = 700\n"
    assert s.count(a) == 1
    s = s.replace(a, a + LOADER, 1)
    o = """    ents = [e for e in ents if _renderable(e)]"""
    assert s.count(o) == 1
    s = s.replace(o, """    ents = [e for e in ents if ('%s|%s' % (key, (e.get('id') or '').strip())) not in HIDDEN_XC]
    ents = [e for e in ents if _renderable(e)]""", 1)
    io.open(p, 'w', encoding='utf-8').write(s)
    print('crop builder skips cross-crop flagged entries')

p = '_build_search.py'
s = io.open(p, encoding='utf-8').read()
if 'HIDDEN_XC' not in s:
    a = "MINW = 700\n"
    assert s.count(a) == 1
    s = s.replace(a, a + LOADER, 1)
    o = """        if not ok_img(_img):
            continue"""
    assert s.count(o) == 1
    s = s.replace(o, """        if not ok_img(_img):
            continue
        if ('%s|%s' % (key, (e.get('id') or '').strip())) in HIDDEN_XC:
            continue""", 1)
    io.open(p, 'w', encoding='utf-8').write(s)
    print('search builder skips cross-crop flagged entries')
