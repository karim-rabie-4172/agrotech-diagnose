import io
p = '_build_library_diseases.py'
s = io.open(p, encoding='utf-8').read()
o = """'font:inherit;font-weight:900;padding:0 14px;cursor:pointer">بحث</button></form>')"""
assert s.count(o) == 1
LINK = """'font:inherit;font-weight:900;padding:0 14px;cursor:pointer">بحث</button></form>'
               '<a href="books.html" style="margin:8px 0 0;display:inline-block;font-size:12.5px;'
               'font-weight:800;color:#0b2e22;background:#f4e4b6;border-radius:999px;padding:6px 12px;'
               'text-decoration:none">الكتب والملفات</a>')"""
s = s.replace(o, LINK, 1)
io.open(p, 'w', encoding='utf-8').write(s)
print('library: books link added to the header form block')
