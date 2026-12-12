import io
p = '_build_books.py'
s = io.open(p, encoding='utf-8').read()
o = """KEY2AR.update({'vegetables': 'الخضروات', 'ref-frac': 'مجموعات FRAC', 'section-diseases': 'أمراض المحاصيل',
               'section-products': 'المستحضرات'})"""
assert s.count(o) == 1
s = s.replace(o, """KEY2AR.update({'vegetables': 'الخضروات', 'ref-frac': 'مجموعات FRAC', 'section-diseases': 'أمراض المحاصيل',
               'section-products': 'المستحضرات', 'annex': '', 'disease': ''})""", 1)

# لا نكتب مفتاح إنجليزي في العنوان لو المحصول مش معروف
o = """        nm = KEY2AR.get(k, k)
        return 'دليل زراعة %s' % nm, 'دليل زراعة وإنتاج %s: العروات والمواعيد، التغذية والري، وأهم الأمراض والآفات.' % nm"""
assert s.count(o) == 1
s = s.replace(o, """        nm = KEY2AR.get(k, '')
        if not nm:
            return 'دليل زراعة', 'دليل زراعة وإنتاج: العروات والمواعيد، التغذية والري، وأهم الأمراض والآفات.'
        return 'دليل زراعة %s' % nm, 'دليل زراعة وإنتاج %s: العروات والمواعيد، التغذية والري، وأهم الأمراض والآفات.' % nm""", 1)

o = """        nm = KEY2AR.get(k, k)
        return 'كارت رش %s' % nm, 'كارت خلط ورجعة الرش لمحصول %s: الترتيب والتحذيرات.' % nm"""
assert s.count(o) == 1
s = s.replace(o, """        nm = KEY2AR.get(k, '')
        if not nm:
            return 'كارت رش', 'كارت خلط ورجعة الرش: الترتيب والتحذيرات.'
        return 'كارت رش %s' % nm, 'كارت خلط ورجعة الرش لمحصول %s: الترتيب والتحذيرات.' % nm""", 1)
io.open(p, 'w', encoding='utf-8').write(s)
print('books titles fixed for unknown crop keys')
