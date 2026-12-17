import io

p = '/downloads/hv2/_install_strict.py'
s = io.open(p, encoding='utf-8').read()

helper = '''
from PIL import Image, ImageChops

def _same_image(a, b):
    try:
        ia = Image.open(a).convert('RGB')
        ib = Image.open(b).convert('RGB')
    except Exception:
        return False
    if ia.size != ib.size:
        return False
    return ImageChops.difference(ia, ib).getbbox() is None

def _unique_dst(root, dst):
    base, ext = os.path.splitext(dst)
    for suf in ['-b', '-c', '-d', '-e', '-f', '-g', '-h']:
        cand = base + suf + ext
        if not os.path.exists(root + '/' + cand):
            return cand
    n = 2
    while True:
        cand = '%s-%d%s' % (base, n, ext)
        if not os.path.exists(root + '/' + cand):
            return cand
        n += 1
'''

if '_unique_dst' not in s:
    s = s.replace("ROOT = '/downloads/hv2'", helper + "\nROOT = '/downloads/hv2'", 1)

old = """    dst = 'images/amrad/%s.webp' % os.path.splitext(os.path.basename(src))[0]
    k, ent = resolve(cid)"""
new = """    dst = 'images/amrad/%s.webp' % os.path.splitext(os.path.basename(src))[0]
    if os.path.exists(ROOT + '/' + dst) and not _same_image(ROOT + '/' + dst, src):
        nd = _unique_dst(ROOT, dst)
        print('RENAME %s -> %s (الاسم كان مستخدم لصورة تانية)' % (os.path.basename(dst), os.path.basename(nd)))
        dst = nd
    k, ent = resolve(cid)"""

if 'RENAME' not in s:
    assert old in s
    s = s.replace(old, new, 1)

io.open(p, 'w', encoding='utf-8').write(s)
import ast
ast.parse(io.open(p, encoding='utf-8').read())
print('patched ok')
