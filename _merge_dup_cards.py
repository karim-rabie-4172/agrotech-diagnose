# -*- coding: utf-8 -*-
"""دمج كروت النشرات مع الكروت القديمة اللي هي نفس المرض بالظبط.

شرط الدمج (واحد منهم):
  أ) الاسم بعد شيل اسم المحصول والكلمات الزايدة يبقى متطابق.
  ب) الاسم العلمي (المسبب) متطابق (binomial واحد على الأقل مشترك ومفيش تعارض).

الكارت المدموج بياخد:
  - النص الأكمل (الأعراض والمكافحة) من الاتنين.
  - كل الصور من الاتنين + سطر مصدر وترخيص لكل صورة.
  - المواد الفعالة (اتحاد بدون تكرار).
  - الاسم القديم (مش بنغيّر اسم كارت موجود).
"""
import glob
import json
import os
import re
import sys

DRY = '--apply' not in sys.argv

CROP_WORDS = {'محصول', 'محاصيل', 'فى', 'في', 'على', 'مرض', 'امراض', 'فيروس', 'فطرى', 'بكتيرى',
              'نقص', 'عنصر', 'ال', 'و'}
PEST = ('خنفساء','حشر','دود','فراش','اكاروس','حلم','تربس','ذباب','نيماتود','قوقع','فار','طير')
MULTI = (' – ', ' — ')
LATIN = re.compile(r'[A-Z][a-z]{3,}\s+[a-z]{3,}')
HOSTS = {'beta vulgaris', 'solanum lycopersicum', 'solanum tuberosum', 'cucumis sativus',
         'capsicum annuum', 'allium cepa', 'allium sativum', 'vitis vinifera', 'citrus sinensis',
         'citrus limon', 'mangifera indica', 'zea mays', 'triticum aestivum', 'oryza sativa',
         'hordeum vulgare', 'gossypium hirsutum', 'olea europaea', 'lactuca sativa',
         'brassica oleracea', 'daucus carota', 'phaseolus vulgaris', 'vicia faba',
         'solanum melongena', 'pisum sativum', 'cicer arietinum', 'arachis hypogaea',
         'helianthus annuus', 'sesamum indicum', 'linum usitatissimum', 'hibiscus sabdariffa',
         'vigna unguiculata', 'colocasia esculenta', 'raphanus sativus', 'carum carvi', 'lupinus albus'}


def nrm(s):
    s = str(s or '')
    s = re.sub(r'[\u064B-\u0652\u0640]', '', s)
    s = s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه')
    s = re.sub(r'[\(\)\-–—،,\.«»/]', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()


def key_of(name, crop_ar):
    words = [w for w in nrm(name).split() if w not in CROP_WORDS and w not in nrm(crop_ar).split()]
    return ' '.join(words)


def binomials(card):
    txt = ' '.join(str(card.get(k) or '') for k in ('en', 'pathogen'))
    return set(m.group(0).lower() for m in LATIN.finditer(txt))


def merged_card(old, bul):
    m = dict(old)
    # النص الأكمل
    for f in ('symptoms', 'control'):
        a, b = str(old.get(f) or ''), str(bul.get(f) or '')
        m[f] = b if len(b) > len(a) else a
    # الاسم العلمي/الإنجليزي
    m['en'] = bul.get('en') or old.get('en') or ''
    m['cause'] = bul.get('cause') or old.get('cause') or ''
    m['kind'] = bul.get('kind') or old.get('kind')
    m['sec'] = bul.get('sec') or old.get('sec')
    # المواد الفعالة: اتحاد
    acts, seen = [], set()
    for src in (old.get('actives') or [], bul.get('actives') or []):
        for a in src:
            k = nrm(a.get('actives'))
            if k and k not in seen:
                seen.add(k)
                acts.append(a)
    m['actives'] = acts
    # الصور: اتحاد مع سطر مصدر لكل صورة
    imgs, srcs, lics = [], [], []

    def push(card):
        cs = card.get('img_srcs') or []
        cl = card.get('img_licenses') or []
        for i, im in enumerate(card.get('images') or []):
            if im in imgs:
                continue
            imgs.append(im)
            srcs.append(cs[i] if i < len(cs) and cs[i] else (card.get('img_src') or ''))
            lics.append(cl[i] if i < len(cl) else '')
    push(old)
    push(bul)
    m['images'] = imgs
    m['img_srcs'] = srcs
    m['img_licenses'] = lics
    m['img_src'] = bul.get('img_src') or old.get('img_src') or ''
    # المصادر: مصدر النشرة + مصدر الكارت القديم لو مختلف
    notes = [x for x in (old.get('note'), bul.get('note')) if x]
    m['note'] = ' · '.join(dict.fromkeys(notes))
    if old.get('source') and bul.get('source') and old['source'] != bul['source']:
        m['source'] = bul['source'] + ' · ' + old['source']
    else:
        m['source'] = bul.get('source') or old.get('source') or ''
    m['src_line'] = bul.get('src_line') or old.get('src_line') or ''
    m['bulletin'] = True
    m['merged_from'] = bul.get('name')
    return m


merged, left = [], []
for f in sorted(glob.glob('data/amrad/*.json')):
    if f.endswith('index.json'):
        continue
    cropfile = os.path.basename(f)[:-5]
    cards = json.load(open(f, encoding='utf-8'))
    bulls = [c for c in cards if c.get('bulletin')]
    if not bulls:
        continue
    drop = []
    for b in bulls:
        crop_ar = b.get('crop') or ''
        kb = key_of(b['name'], crop_ar)
        bb = binomials(b)
        target = None
        for o in cards:
            if o is b:
                continue
            if o.get('bulletin') and not o.get('merged_from'):
                continue
            if key_of(o['name'], crop_ar) == kb and kb:
                target = o
                break
            # مطابقة الاسم العلمي مقصورة على مسبب المرض (مش اسم العائل)
            ob = binomials(o) - HOSTS
            bb2 = bb - HOSTS
            shared = (set(key_of(b['name'], crop_ar).split()) &
                      set(key_of(o['name'], crop_ar).split())) - {'بكتيري', 'فطري', 'فيروسي', 'فيروس'}
            if bb2 and ob and (bb2 & ob) and shared and not (bb2 - ob and ob - bb2):
                target = o
                break
        if target is not None:
            nb, no = nrm(b['name']), nrm(target['name'])
            pest_b = any(w in nb for w in PEST)
            pest_o = any(w in no for w in PEST)
            if pest_b != pest_o:
                left.append((cropfile, b['name'], 'نوع مختلف (حشرة/مرض)'))
                target = None
            elif (any(m in b['name'] for m in MULTI) or ' و' in b['name']) and len(b['name']) > len(target['name']) + 8:
                left.append((cropfile, b['name'], 'كارت النشرة بيجمع اكتر من مرض'))
                target = None
        if target is None:
            if not any(x[1] == b['name'] for x in left):
                left.append((cropfile, b['name'], 'مفيش تطابق واضح'))
            continue
        newcard = merged_card(target, b)
        idx = cards.index(target)
        cards[idx] = newcard
        drop.append(b)
        merged.append((cropfile, b['name'], target['name'],
                       len(newcard['images']), len(newcard['actives'])))
    for b in drop:
        cards.remove(b)
    if drop and not DRY:
        json.dump(cards, open(f, 'w', encoding='utf-8'), ensure_ascii=False)

print(('DRY RUN — ' if DRY else '') + 'merged: %d | left alone: %d' % (len(merged), len(left)))
print('--- اتحوّل:')
for m in merged:
    print('  [%s] «%s» ← «%s» | صور %d | مواد %d' % m)
print('--- اتساب:')
for l in left:
    print('  [%s] %s — %s' % l)
