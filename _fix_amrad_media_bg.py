# -*- coding: utf-8 -*-
"""يخلي خلفية مربع صورة كارت المرض فاتحة (نفس لون الكارت) بدل الغامق، ويسيب الصورة contain.
بيتطبق على amrad.html وبلوكات المحاصيل بعد أي حزمة جديدة:  python3 _fix_amrad_media_bg.py .
"""
import glob, io, os, re, sys

LIGHT = '#eef0e8'  # نفس درجة خلفية الكارت الفاتحة
PAT = re.compile(r'(media\{[^}]*?)background:\s*#0b2e22')


def main(root):
    total = 0
    files = [os.path.join(root, 'amrad.html')] + sorted(glob.glob(os.path.join(root, 'amrad-crop-*.html')))
    for p in files:
        if not os.path.exists(p):
            continue
        s = io.open(p, encoding='utf-8').read()
        s2, n = PAT.subn(lambda m: m.group(1) + 'background:' + LIGHT, s)
        if n:
            io.open(p, 'w', encoding='utf-8').write(s2)
            total += n
    print('media background rules fixed:', total)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '.')
