import io

p = '_build_refs.py'
s = io.open(p, encoding='utf-8').read()

o = """        pub, title = split_src(s)
        key = (pub + ' — ' + title) if pub else title
        key = re.sub(r'\\s+', ' ', key)"""
assert s.count(o) == 1
s = s.replace(o, """        pub, title = split_src(s)
        base = re.split(r'\\s+—\\s+|\\s+لوحات\\s+|\\s+\\(', title)[0].strip()
        key = (pub + '|' + base) if pub else base
        key = re.sub(r'\\s+', ' ', key)""", 1)

o = """        if not any(w in title for w in BOOK_WORDS):"""
assert s.count(o) == 1
s = s.replace(o, """        if not any(w in base for w in BOOK_WORDS):""", 1)

o = """    pub, title = split_src(full_text[k])"""
assert s.count(o) == 1
s = s.replace(o, """    pub, _t = split_src(full_text[k])
    title = re.split(r'\\s+—\\s+|\\s+لوحات\\s+|\\s+\\(', _t)[0].strip()""", 1)
io.open(p, 'w', encoding='utf-8').write(s)
print('refs: merged chapter variants')

# --- books builder: include the references section ---
p = '_build_books.py'
s = io.open(p, encoding='utf-8').read()
o = """page = HTML.replace('__CARDS__', '\\n'.join(CARDS))"""
assert s.count(o) == 1
s = s.replace(o, """refs = ''
try:
    refs = io.open('/tmp/refs_section.html', encoding='utf-8').read()
except Exception:
    refs = ''
page = HTML.replace('__CARDS__', '\\n'.join(CARDS) + '\\n' + refs)""", 1)

o = """.bk{display:flex;gap:11px;"""
assert s.count(o) == 1
s = s.replace(o, """.rf{background:#fff;border:1.5px solid #e3ddcc;border-radius:16px;padding:12px 13px}
.rf b{display:block;font-size:14px;line-height:1.55;margin-bottom:3px}
.rf p{margin:0 0 4px;font-size:12.5px;color:#4d6156}
.nolink{display:inline-block;margin-top:4px;font-size:11.5px;font-weight:800;color:#8a8f88;background:#f1efe7;border-radius:999px;padding:5px 11px}
.bk{display:flex;gap:11px;""", 1)
io.open(p, 'w', encoding='utf-8').write(s)
print('books builder: references section wired')
