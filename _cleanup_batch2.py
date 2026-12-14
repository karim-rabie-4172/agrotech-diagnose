# -*- coding: utf-8 -*-
"""مراجعة توافق المحصول — دفعة ٢: صور مش محصول الكارت أو مش أعراض."""
import io, json, os, glob

ROOT = os.path.dirname(os.path.abspath(__file__))
REJECT = [
    # مش أعراض خالص: فطر عيش الغراب على جذع شجرة (الزيتون / عفن الجذور والتاج)
    ('images/amrad/amrad-olive-p125.webp', None),
    # لوح خشب منقّر بنقط سودا — مش ورقة بصل (البصل / التبقع البنفسجي)
    ('images/amrad/amrad-onion-06-purple-blotch-2.webp', None),
]

d = json.load(io.open(os.path.join(ROOT, 'data', 'amrad.json'), encoding='utf-8'))
removed = []
for path, only in REJECT:
    for sec in d['sections']:
        for c in sec['cards']:
            ims = c.get('images') or []
            if path not in ims:
                continue
            if only and (c['crop'], c['name']) != only:
                continue
            c['images'] = [x for x in ims if x != path]
            if not c['images']:
                c['img_src'] = ''
            removed.append((c['crop'], c['name'], os.path.basename(path)))
json.dump(d, io.open(os.path.join(ROOT, 'data', 'amrad.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# امسح الملف من الديسك لو مبقى مذكور في أي json/html
for path, _ in REJECT:
    still = False
    for f in glob.glob(os.path.join(ROOT, '*.html')) + glob.glob(os.path.join(ROOT, 'data', '*.json')):
        try:
            if path in io.open(f, encoding='utf-8').read():
                still = True
                print('still referenced in', os.path.basename(f), path)
                break
        except Exception:
            pass
    if not still and os.path.exists(os.path.join(ROOT, path)):
        os.remove(os.path.join(ROOT, path))
        print('deleted file', path)

print('removed', len(removed))
for r in removed:
    print(' -', r[0], '|', r[1], '|', r[2])
