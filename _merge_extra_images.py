import csv, io, json, os, re, sys
from PIL import Image

ROOT = '/tmp/agro'
AM = os.path.join(ROOT, 'data', 'amrad.json')


def norm(s):
    s = re.sub(r'[\u064B-\u0652\u0640]', '', s or '')
    s = s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه')
    return re.sub(r'\s+', ' ', s).strip()


def main(base):
    d = json.load(io.open(AM, encoding='utf-8'))
    rows = list(csv.DictReader(io.open(os.path.join(base, 'manifest.csv'), encoding='utf-8-sig')))
    added = skipped = 0
    for r in rows:
        crop = (r.get('crop_ar') or '').strip()
        name = (r.get('disease_ar') or '').strip()
        f = (r.get('filename') or '').strip()
        src = f if os.path.isabs(f) else os.path.join(base, f)
        if not os.path.exists(src):
            src = os.path.join(base, 'images', os.path.basename(f))
        if not os.path.exists(src):
            print('MISSING', f)
            continue
        card = None
        for s in d['sections']:
            for c in s['cards']:
                if norm(c.get('crop')) == norm(crop) and norm(c.get('name')) == norm(name):
                    card = c
                    break
            if card:
                break
        if not card:
            for s in d['sections']:
                for c in s['cards']:
                    if norm(c.get('crop')) == norm(crop) and norm(c.get('name')) == norm(name + ' في ' + crop):
                        card = c
                        break
                if card:
                    break
        if not card:
            print('NO CARD', crop, name)
            continue
        im = Image.open(src).convert('RGB')
        if im.width > 800:
            im = im.resize((800, round(im.height * 800 / im.width)), Image.LANCZOS)
        slug = re.sub(r'[^a-z0-9]+', '-', os.path.splitext(os.path.basename(f))[0].lower()).strip('-')
        out = 'images/amrad/%s.webp' % slug
        im.save(os.path.join(ROOT, out), 'WEBP', quality=75, method=6)
        imgs = card.get('images') or []
        if out in imgs:
            skipped += 1
            continue
        imgs.append(out)
        card['images'] = imgs
        creds = card.get('img_srcs') or []
        while len(creds) < len(imgs) - 1:
            creds.append(card.get('img_src') or '')
        page = (r.get('page') or '').strip()
        cred = 'المصدر: ' + (r.get('credit') or '').strip() + ((' — ص' + page) if page and not page.lower().startswith('http') else '')
        creds.append(cred)
        card['img_srcs'] = creds
        if not card.get('img_src'):
            card['img_src'] = creds[0]
        added += 1
    json.dump(d, io.open(AM, 'w', encoding='utf-8'), ensure_ascii=False)
    print('extra images added', added, 'skipped', skipped)


if __name__ == '__main__':
    main(sys.argv[1])
