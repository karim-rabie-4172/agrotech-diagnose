import io
p = '_build_refs.py'
s = io.open(p, encoding='utf-8').read()
o = """def split_src(s):
    parts = re.split(r'\\s+—\\s+', s, maxsplit=1)
    if len(parts) == 2:
        return parts[0].strip(), parts[1].strip()
    return '', s.strip()"""
assert s.count(o) == 1
s = s.replace(o, """DETAIL_START = ('لوحات', 'صورة', 'صور', 'فصل', 'الجزء', 'ص ')


def split_src(s):
    parts = re.split(r'\\s+—\\s+', s, maxsplit=1)
    if len(parts) == 2:
        left, right = parts[0].strip(), parts[1].strip()
        # لو الجزء اليمين تفصيل (لوحات/صورة/فصل) يبقى الشمال هو عنوان الكتاب
        if right.startswith(DETAIL_START):
            return '', left
        return left, right
    return '', s.strip()""", 1)
io.open(p, 'w', encoding='utf-8').write(s)
print('refs: title/publisher order fixed')
