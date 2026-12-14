import io, os, re, json, csv, glob
from PIL import Image

ROOT = '/tmp/agro'
AM = os.path.join(ROOT, 'data', 'amrad.json')
SEC = {'fungal': 'مرض فطري', 'bacterial': 'مرض بكتيري', 'viral': 'مرض فيروسي',
       'nematode': 'نيماتودا', 'deficiency': 'نقص عنصري', 'insects': 'آفة حشرية', 'other': 'أخرى'}


def norm(s):
    s = re.sub(r'[\u064B-\u0652\u0640]', '', s or '')
    s = s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه')
    return re.sub(r'\s+', ' ', s).strip()


def basenorm(n):
    n = re.sub(r'\([^)]*\)', '', n or '')
    n = norm(n)
    for w in ('ال', ' في '):
        n = n.replace(w, ' ')
    return re.sub(r'\s+', ' ', n).strip()


def guess_sec(name):
    n = name or ''
    if any(w in n for w in ('فيروس', 'موزايك', 'تبرقش', 'تجعد', 'فيروسات')):
        return 'viral'
    if any(w in n for w in ('نيماتود',)):
        return 'nematode'
    if any(w in n for w in ('نقص',)):
        return 'deficiency'
    if any(w in n for w in ('بكتير', 'لفحة بكتيرية', 'تبقع بكتيري', 'تقرح بكتيري')):
        return 'bacterial'
    if any(w in n for w in ('حشر', 'آف', 'دودة', 'ذبابة', 'تربس', 'عنكبوت', 'بق ', 'منّ', 'حلزون', 'قواقع', 'فئران', 'قوارض', 'أكاروس')):
        return 'insects'
    if any(w in n for w in ('فطر', 'عفن', 'أعفان', 'صدأ', 'بياض', 'تبقع', 'أنثراكنوز', 'ذبول',
                            'لفحة', 'جرب', 'تقرح', 'موت البادرات', 'سخونة', 'تدهور', 'تقزم')):
        return 'fungal'
    return 'other'


def make_webp(src, base):
    im = Image.open(src).convert('RGB')
    if im.width > 800:
        im = im.resize((800, round(im.height * 800 / im.width)), Image.LANCZOS)
    out = os.path.join(ROOT, 'images', 'amrad', base + '.webp')
    im.save(out, 'WEBP', quality=75, method=6)
    return 'images/amrad/' + base + '.webp'


def main():
    d = json.load(io.open(AM, encoding='utf-8'))
    secs = {s['key']: s for s in d['sections']}
    idx = {}
    baseidx = set()
    for s in d['sections']:
        for c in s.get('cards', []):
            idx[(norm(c.get('crop')), norm(c.get('name')))] = c
            baseidx.add((norm(c.get('crop')), basenorm(c.get('name'))))

    dirs = sorted({os.path.dirname(p) for p in glob.glob('/tmp/*/manifest.csv')})
    created = 0
    for base in dirs:
        man = os.path.join(base, 'manifest.csv')
        try:
            rows = list(csv.DictReader(io.open(man, encoding='utf-8-sig')))
        except Exception as e:
            print('BAD', man, e)
            continue
        if not rows or 'symptoms_ar' not in rows[0]:
            continue
        for r in rows:
            crop = (r.get('crop_ar') or '').strip()
            name = (r.get('disease_ar') or '').strip()
            if not crop or not name:
                continue
            key = (norm(crop), norm(name))
            alt = (norm(crop), norm(name + ' في ' + crop))
            if key in idx or alt in idx:
                continue
            if (norm(crop), basenorm(name)) in baseidx:
                continue
            f = (r.get('filename') or '').strip()
            src = os.path.join(base, f) if f else ''
            if not os.path.exists(src):
                src2 = os.path.join(base, 'images', os.path.basename(f))
                src = src2 if os.path.exists(src2) else ''
            sec = guess_sec(name)
            credit = (r.get('credit') or '').strip()
            page = (r.get('page') or '').strip()
            img_src = 'المصدر: ' + credit + ((' — ص' + page) if page and not page.lower().startswith('web') else '')
            actives = []
            at = (r.get('active_ar') or '').strip()
            if at:
                for chunk in re.split(r'[؛;\n]+', at):
                    chunk = chunk.strip()
                    if chunk:
                        actives.append({'trade': '', 'actives': chunk, 'rate': '', 'phi': ''})
            card = {
                'name': name, 'crop': crop, 'sec': sec, 'kind': SEC[sec],
                'shared': '', 'reason': '',
                'en': (r.get('disease_en') or '').strip(),
                'symptoms': (r.get('symptoms_ar') or '').strip(),
                'control': (r.get('control_ar') or '').strip() or 'تحت الاستكمال',
                'actives': actives, 'note': (r.get('note_ar') or '').strip(),
                'images': [], 'img_src': img_src,
            }
            if src:
                slug = re.sub(r'[^a-z0-9]+', '-', os.path.splitext(os.path.basename(f))[0].lower()).strip('-')
                try:
                    card['images'] = [make_webp(src, slug)]
                except Exception as e:
                    print('IMGFAIL', f, e)
            secs[sec]['cards'].append(card)
            idx[key] = card
            baseidx.add((norm(crop), basenorm(name)))
            created += 1
            print('NEW', crop, '|', name, '|', sec)
    json.dump(d, io.open(AM, 'w', encoding='utf-8'), ensure_ascii=False)
    print('created', created)


if __name__ == '__main__':
    main()
