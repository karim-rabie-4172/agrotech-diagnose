# -*- coding: utf-8 -*-
"""يضيف دفعة كروت أمراض من نشرات وزارة الزراعة إلى صفحة الأمراض (amrad.html).

الاستخدام:
    python3 _add_bulletin_cards.py <zip-or-folder> [--crop-key KEY] [--dry]

- يقرأ JSON فيه لستة كروت بمفاتيح: id, crop, name_ar, name_en, pathogen,
  symptoms, control, source{bulletin,pages}, images[{file,width,height,note}]
- يحوّل الصور إلى images/amrad/<slug>-<n>.webp (تكبير ×2 بـ LANCZOS + unsharp)
- يدمج الكروت في data/amrad.json (مفتاح التكرار: المحصول + الاسم العربي)
- يعيد بناء data/amrad/<key>.json و data/amrad/index.json
- يضيف زرار المحصول في amrad.html لو المحصول جديد
- آمن للتشغيل المتكرر: نفس الدفعة تُستبدل مش تتكرر
"""
import io, json, os, re, sys, glob, zipfile, shutil, unicodedata

ROOT = os.path.dirname(os.path.abspath(__file__))
SECT = ['fungal', 'bacterial', 'viral', 'nematode', 'other', 'insects', 'deficiency']
KIND = {'fungal': 'مرض فطري', 'bacterial': 'مرض بكتيري', 'viral': 'مرض فيروسي',
        'nematode': 'نيماتودا', 'other': 'أخرى', 'insects': 'آفة حشرية', 'deficiency': 'نقص عنصر'}
PHYSIO = 'عيب فسيولوجي'
ALIAS = {'الذرة الشامية': 'maize', 'الذرة الشاميه': 'maize', 'ذرة شامية': 'maize',
         'الموالح والحمضيات': 'citrus', 'الحمضيات': 'citrus',
         'بنجر السكر': 'sugarbeet', 'الفول البلدي': 'faba', 'فول بلدي': 'faba'}


def norm(s):
    s = unicodedata.normalize('NFKC', str(s or ''))
    s = re.sub(r'[\u064B-\u0652\u0640]', '', s)
    s = s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه')
    return re.sub(r'\s+', ' ', s).strip()


def slug(s):
    out = re.sub(r'[^a-z0-9]+', '-', str(s).lower()).strip('-')
    return out or 'card'


def card_blob(card):
    return norm(' '.join(str(card.get(k, '')) for k in
                        ('id', 'name_ar', 'name_en', 'kind', 'sec', 'pathogen', 'cause')))


DEFAULT_NOTE = 'المستحضرات والجرعات كما وردت في النشرة.'


def _card_note(card):
    n = (card.get('note') or '').strip()
    if n and n != DEFAULT_NOTE:
        return n
    return (card.get('control_note') or card.get('img_note') or n or DEFAULT_NOTE)


def is_parasitic_weed(card):
    return bool(re.search(r'orobanche|هالوك|cuscuta|حامول|striga|هالوك', card_blob(card)))


def is_physio(card):
    if card.get('sec') in ('physio', 'physiological'):
        return True
    blob = card_blob(card)
    if re.search(r'فسيولوج|physiolog', blob):
        return True
    if card.get('cause') and not str(card.get('pathogen') or '').strip():
        return True
    return False


def infer_sec(card):
    blob = card_blob(card)
    if is_parasitic_weed(card):
        return 'other'
    if card.get('sec') in KIND:
        return card['sec']
    if is_physio(card):
        # نقص عنصر (زي عفن الطرف الزهري = نقص كالسيوم) يفضل في قسم نقص العناصر
        if re.search(r'نقص|deficien', blob) and re.search(r'كالسيوم|calcium|بورون|boron', blob):
            return 'deficiency'
        return 'other'
    blob = norm(' '.join(str(card.get(k, '')) for k in ('id', 'name_ar', 'name_en', 'pathogen', 'kind')))
    if re.search(r'بكتير|bacteri|ralstonia|pseudomonas|xanthomonas|erwinia|pectobact', blob):
        return 'bacterial'
    if re.search(r'فيروس|virus|viroid', blob):
        return 'viral'
    if re.search(r'نيماتود|nematod|meloidogyne', blob):
        return 'nematode'
    if re.search(r'حشر|افه|insect|pest|acari|mite', blob):
        return 'insects'
    if re.search(r'نقص|deficien', blob):
        return 'deficiency'
    return 'fungal'


AMOUNT = re.compile(r'((?:\d|١|٢|٣|٤|٥|٦|٧|٨|٩|٠)[^،؛]*?(?:لتر|فدان|كجم|كيلو|جم|سم3|سم 3|طن|متر|م2|%)[^،؛]*)')


def parse_actives(control):
    """يستخرج سطور المستحضرات والجرعات من نص المكافحة كما وردت في النشرة."""
    rows, seen = [], set()
    lines = []
    for raw in re.split(r'[\n]', str(control or '')):
        raw = re.sub(r'^[-•*\s]*', '', raw.strip())
        raw = re.sub(r'^رش النباتات في الحقل\s*', '', raw)
        parts = re.split(r'\s+أو\s+', raw)
        if len(parts) > 1 and all(AMOUNT.search(x) for x in parts):
            lines.extend(parts)
        else:
            lines.append(raw)
    for raw in lines:
        line = raw.strip().rstrip('.،').strip()
        if not line:
            continue
        if not AMOUNT.search(line):
            continue
        line = re.sub(r'^[-•*\s]*', '', line)
        line = re.sub(r'^(أو|او)\s+', '', line)
        line = re.sub(r'^بال', '', line)
        name, rate = '', ''
        m = re.match(r'^(.*?)\s*(?:بمعدل|بمعدلات|بمقدار)\s*(.+)$', line)
        if m:
            name, rate = m.group(1).strip(), m.group(2).strip()
        else:
            m = AMOUNT.search(line)
            if m:
                name = line[:m.start()].strip()
                rate = line[m.start():].strip()
        if not name or not rate:
            continue
        key = norm(name)
        if key in seen:
            continue
        seen.add(key)
        rows.append({'actives': name, 'rate': rate, 'phi': 'حسب المستحضر'})
    return rows


def convert_images(files, out_prefix, rel_dir='images/amrad'):
    """يكبّر صور النشرة ×2 بجودة معقولة ويحفظها webp. يرجع المسارات النسبية."""
    from PIL import Image, ImageFilter
    out = []
    dst_dir = os.path.join(ROOT, rel_dir)
    os.makedirs(dst_dir, exist_ok=True)
    for i, f in enumerate(files, 1):
        base = slug(os.path.splitext(os.path.basename(f))[0])
        name = '%s-%02d.webp' % (out_prefix, i)
        dst = os.path.join(dst_dir, name)
        im = Image.open(f).convert('RGB')
        w, h = im.size
        # الشرائط العريضة (زي UC IPM 1250x365) بنسيبها كاملة بعرض الكارت ومفيش قص
        scale = 2 if max(w, h) < 700 else 1
        if scale > 1:
            im = im.resize((w * scale, h * scale), Image.LANCZOS)
            im = im.filter(ImageFilter.UnsharpMask(radius=1.2, percent=55, threshold=2))
        im.save(dst, 'WEBP', quality=88, method=6)
        out.append(rel_dir + '/' + name)
    return out


def key_of_crop(crop_ar, index):
    k = crop_key_for(crop_ar, index)
    if k:
        return k
    n = norm(crop_ar)
    for c in index.get('crops', []):
        if norm(c.get('key') or '') == n:
            return c['key']
    return None


def per_img_credit(card, n, fallback):
    """سطر مصدر لكل صورة من حقل note لو فيه «المصدر:»، وإلا سطر مصدر النشرة."""
    out = []
    ims = card.get('images') or []
    for i in range(n):
        note = ''
        if i < len(ims) and isinstance(ims[i], dict):
            note = str(ims[i].get('note') or '')
        note = note.strip()
        if note and len(note) <= 240:
            out.append(note)
            continue
        m = re.search(r'المصدر\s*:.*$', note)
        out.append(m.group(0).strip() if m else fallback)
    return out


def per_img_license(card, n):
    out = []
    ims = card.get('images') or []
    for i in range(n):
        note = ''
        if i < len(ims) and isinstance(ims[i], dict):
            note = str(ims[i].get('note') or '') + ' ' + str(ims[i].get('license') or '')
        m = re.search(r'(CC[ -]BY(?:[ -]SA)?\s*[\d.]*|CC0\s*[\d.]*|Public domain|ملكية عامة)', note)
        out.append(m.group(1).strip() if m else '')
    return out


def crop_key_for(crop_ar, index):
    for c in index['crops']:
        if norm(c['ar']) == norm(crop_ar):
            return c['key']
    for alias, key in ALIAS.items():
        if norm(alias) == norm(crop_ar):
            return key
    return None


def next_key(crop_ar, page_files):
    for f in page_files:
        try:
            s = io.open(f, encoding='utf-8').read(4000)
        except Exception:
            continue
        m = re.search(r'<span class="am-b"[^>]*>([^<]+)</span>', s)
        if m and norm(m.group(1)) == norm(crop_ar):
            return os.path.basename(f)[len('amrad-crop-'):-len('.html')]
    base = slug(crop_ar)
    if not re.match(r'^[a-z0-9-]+$', base) or base == 'card':
        base = 'crop-%d' % (abs(hash(norm(crop_ar))) % 100000)
    return base


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    dry = '--dry' in sys.argv
    force_images = '--force-images' in sys.argv
    union_images = '--union' in sys.argv
    crop_key_override = None
    for a in sys.argv[1:]:
        if a.startswith('--crop-key='):
            crop_key_override = a.split('=', 1)[1]
    if not args:
        print('usage: python3 _add_bulletin_cards.py <zip-or-folder> [--crop-key=KEY] [--dry]')
        return 2
    src = args[0]
    tmp = None
    if os.path.isdir(src):
        workdir = src
    else:
        tmp = os.path.join('/tmp', 'bulletin_' + slug(os.path.basename(src)))
        shutil.rmtree(tmp, ignore_errors=True)
        os.makedirs(tmp)
        with zipfile.ZipFile(src) as z:
            z.extractall(tmp)
        workdir = tmp

    # 1) لاقي ملف الكروت
    payload = None
    for f in sorted(glob.glob(os.path.join(workdir, '**', '*.json'), recursive=True)):
        try:
            d = json.load(io.open(f, encoding='utf-8'))
        except Exception:
            continue
        if isinstance(d, list) and d and isinstance(d[0], dict) and 'name_ar' in d[0]:
            payload = d
            cards_json = f
            break
        if isinstance(d, dict) and isinstance(d.get('cards'), list):
            payload = d['cards']
            cards_json = f
            break
    if not payload:
        print('ERROR: مفيش JSON فيه كروت (name_ar) في', workdir)
        return 3

    master_path = os.path.join(ROOT, 'data', 'amrad.json')
    master = json.load(io.open(master_path, encoding='utf-8'))
    index_path = os.path.join(ROOT, 'data', 'amrad', 'index.json')
    index = json.load(io.open(index_path, encoding='utf-8'))
    secs = {s['key']: s for s in master['sections']}

    added, updated, touched_crops, new_crops = [], [], set(), []
    pending = {}
    skipped = []
    merged_names = []
    for card in payload:
        crop_ar = card.get('crop') or ''
        sec = infer_sec(card)
        src_obj = card.get('source') or {}
        if isinstance(src_obj, str):
            src_obj = {'bulletin': src_obj}
        bulletin = src_obj.get('bulletin') or card.get('bulletin') or ''
        pages = str(src_obj.get('pages') or card.get('pages') or '').strip()
        src_line = 'المصدر: ' + bulletin + (' — صفحة ' + pages if pages else '') if bulletin else ''

        key = crop_key_override or crop_key_for(crop_ar, index)
        if not key:
            key = next_key(crop_ar, glob.glob(os.path.join(ROOT, 'amrad-crop-*.html')))
            new_crops.append((crop_ar, key))

        json_dir = os.path.dirname(cards_json)
        img_files = []
        for im in (card.get('images') or []):
            f = im['file'] if isinstance(im, dict) else str(im)
            cands = [f] if os.path.isabs(f) else [
                os.path.join(json_dir, f),
                os.path.join(json_dir, os.path.basename(f)),
                os.path.join(workdir, f),
                os.path.join(workdir, 'images', os.path.basename(f)),
                os.path.join(json_dir, 'images', os.path.basename(f)),
            ]
            for cnd in cands:
                if os.path.exists(cnd):
                    img_files.append(cnd)
                    break

        if dry:
            images_rel = ['(dry)'] * len(img_files)
        else:
            images_rel = convert_images(img_files, '%s-%s' % (key, slug(card.get('id') or card['name_ar'])))

        name_en = (card.get('name_en') or '').strip()
        pathogen = (card.get('pathogen') or '').strip()
        en = name_en + (' — ' + pathogen if pathogen and pathogen not in name_en else '')

        entry = {
            'name': card['name_ar'].strip(),
            'crop': crop_ar,
            'sec': sec,
            'kind': ('حشيشة متطفلة' if is_parasitic_weed(card) else
                     (PHYSIO if (sec == 'other' and is_physio(card)) else KIND[sec])),
            'en': en,
            'symptoms': card.get('symptoms', ''),
            'cause': card.get('cause', ''),
            'control': card.get('control', ''),
            'actives': card.get('actives') or ([] if card.get('control_note') else parse_actives(card.get('control'))),
            'note': _card_note(card),
            'images': images_rel,
            'img_src': src_line,
            'img_srcs': per_img_credit(card, len(images_rel), src_line),
            'img_licenses': per_img_license(card, len(images_rel)),
            'src_line': src_line,
            'bulletin': True,
            'src_id': card.get('id', ''),
        }

        pending.setdefault(crop_ar, []).append(entry)
        touched_crops.add(crop_ar)

    if dry:
        print(json.dumps({'dry': True, 'added': added, 'updated': updated,
                          'crops': sorted(touched_crops), 'new_crops': new_crops}, ensure_ascii=False, indent=1))
        return 0

    # 2) ملف المحصول هو مصدر الحقيقة (فيه تعديلات متأخرة مش موجودة في amrad.json)
    index_path = os.path.join(ROOT, 'data', 'amrad', 'index.json')
    index = json.load(io.open(index_path, encoding='utf-8'))
    for crop_ar, key in new_crops:
        if any(norm(c['ar']) == norm(crop_ar) for c in index['crops']):
            continue
        if any(c.get('key') == key for c in index['crops']):
            continue  # نفس المفتاح موجود بالفعل
        index['crops'].append({'ar': crop_ar, 'key': key, 'n': 0, 'counts': {}})
    for crop_ar in touched_crops:
        key = key_of_crop(crop_ar, index)
        cpath = os.path.join(ROOT, 'data', 'amrad', key + '.json')
        cards = []
        if os.path.exists(cpath):
            cards = json.load(io.open(cpath, encoding='utf-8'))
        for e in pending[crop_ar]:
            hit = None
            for c in cards:
                if norm(c.get('name')) == norm(e['name']):
                    hit = c
                    break
            if hit is not None:
                merged = dict(hit)
                merged.update(e)
                if union_images and hit.get('images') and e.get('images'):
                    union = list(e['images'])
                    srcs = list(e.get('img_srcs') or [])
                    lics = list(e.get('img_licenses') or [])
                    old_srcs = hit.get('img_srcs') or []
                    old_lics = hit.get('img_licenses') or []
                    for i, im in enumerate(hit['images']):
                        if im not in union:
                            union.append(im)
                            srcs.append(old_srcs[i] if i < len(old_srcs) else (hit.get('img_src') or ''))
                            lics.append(old_lics[i] if i < len(old_lics) else '')
                    merged['images'] = union
                    merged['img_srcs'] = srcs
                    merged['img_licenses'] = lics
                if (not e.get('images') and hit.get('images')) and not force_images:
                    merged['images'] = hit['images']
                    merged['img_srcs'] = hit.get('img_srcs') or []
                    merged['img_licenses'] = hit.get('img_licenses') or []
                    if hit.get('img_src'):
                        merged['img_src'] = hit['img_src']
                if not (e.get('src_line') or '').strip() and (hit.get('src_line') or '').strip():
                    merged['src_line'] = hit['src_line']
                if not (e.get('img_src') or '').strip() and (hit.get('img_src') or '').strip():
                    merged['img_src'] = hit['img_src']
                if not e.get('actives') and hit.get('actives'):
                    merged['actives'] = hit['actives']
                merged['bulletin'] = True
                hit.clear(); hit.update(merged)
                merged_names.append(crop_ar + ' — ' + e['name'])
            else:
                cards.append(e)
        json.dump(cards, io.open(cpath, 'w', encoding='utf-8'), ensure_ascii=False)
        counts = {}
        for c in cards:
            counts[c['sec']] = counts.get(c['sec'], 0) + 1
        for c in index['crops']:
            if norm(c['ar']) == norm(crop_ar):
                c['n'] = len(cards)
                c['counts'] = counts
                c['key'] = key
    json.dump(index, io.open(index_path, 'w', encoding='utf-8'), ensure_ascii=False)

    # 3) amrad.json: إضافة/تحديث نفس الكروت بس (مش إعادة بناء)
    for crop_ar, entries in pending.items():
        for e in entries:
            if (crop_ar + ' — ' + e['name']) in skipped:
                continue
            target = secs[e['sec']]['cards']
            hit = None
            for c in target:
                if norm(c.get('crop')) == norm(crop_ar) and norm(c.get('name')) == norm(e['name']):
                    hit = c
                    break
            if hit is not None:
                hit.update(e)
            else:
                target.append(e)
    json.dump(master, io.open(master_path, 'w', encoding='utf-8'), ensure_ascii=False)

    # 4) زرار المحصول في amrad.html لو جديد
    html_path = os.path.join(ROOT, 'amrad.html')
    html = io.open(html_path, encoding='utf-8').read()
    added_btns = []
    for crop_ar, key in new_crops:
        if ('data-key="%s"' % key) in html:
            continue
        btn = ('<button class="am-crop" data-key="%s" type="button" data-crop="%s" aria-pressed="false">'
               '<i style="background:#4e7c33"></i>%s</button>') % (key, crop_ar, crop_ar)
        marker = '<button class="am-crop" type="button" data-crop="كل المحاصيل"'
        if marker in html:
            html = html.replace(marker, btn + marker, 1)
        else:
            html = html.replace('</div>\n    <div class="am-tools">', btn + '</div>\n    <div class="am-tools">', 1)
        added_btns.append(key)
    if added_btns:
        io.open(html_path, 'w', encoding='utf-8').write(html)

    added = [e['name'] for k, v in pending.items() for e in v]
    added = [n for n in added if n not in [x.split(' — ')[-1] for x in merged_names]]
    updated = []
    print(json.dumps({'cards_in_file': len(payload), 'added': added, 'updated': updated,
                      'crops': sorted(touched_crops), 'new_crop_buttons': added_btns,
                      'merged_existing': merged_names,
                      'total_cards': sum(len(s['cards']) for s in master['sections'])},
                     ensure_ascii=False, indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main())
