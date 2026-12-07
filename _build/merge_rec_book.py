# -*- coding: utf-8 -*-
"""يدمج فهرس كتاب التوصيات (2026) في data/products.json بدون إعادة بناء الصفحات.
الاستخدام: python3 _build/merge_rec_book.py /downloads/rec-book-2026.json
يقبل صفوف بمفاتيح عربية أو إنجليزية، ويتجاهل أي صف ناقص الاسم التجاري أو المادة الفعالة."""
import json, sys, re, hashlib

MAP = {
    'crop': ['crop','محصول','المحصول'],
    'pest': ['pest','disease','آفة','الآفة','مرض','المرض','الآفة/المرض'],
    'trade': ['trade','trade_name','اسم تجاري','الاسم التجاري','trade_name_ar'],
    'active': ['active','active_ingredient','مادة فعالة','المادة الفعالة','active_ingredient_en'],
    'active_ar': ['active_ar','مادة فعالة عربي','المادة الفعالة بالعربي'],
    'form': ['form','formulation','concentration','تركيز','التركيز','التحضير'],
    'rate': ['rate','المعدل','الجرعة','dose'],
    'phi': ['phi','phi_days','فترة الأمان','فترة الامان'],
    'page': ['page','book_page','صفحة','الصفحة','رقم الصفحة'],
    'reg_no': ['reg_no','registration','رقم التسجيل'],
    'company': ['company','agent','الشركة','الوكيل'],
    'group': ['group','المجموعة'],
}
def pick(row, key):
    for a in MAP[key]:
        if row.get(a) not in (None, '', '-'):
            return row[a]
    return None

def norm(s):
    s = re.sub(r'[\u064B-\u0652\u0670\u0640]', '', str(s or ''))
    s = re.sub(r'[\u0623\u0625\u0622\u0671]', 'ا', s).replace('\u0649','ي').replace('\u0629','ه')
    return re.sub(r'\s+', ' ', s).strip().lower()

def basekey(part):
    x = re.sub(r'\d+(\.\d+)?\s*%', '', str(part or '')).replace('(',' ').replace(')',' ')
    return re.sub(r'\s+', ' ', x).strip().lower()

def main(path):
    rows = json.load(open(path, encoding='utf-8'))
    if isinstance(rows, dict):
        rows = rows.get('rows') or rows.get('items') or rows.get('products') or []
    db = json.load(open('data/products.json', encoding='utf-8'))
    prods = db['products']
    bykey = {norm(p['trade']) + '|' + norm(basekey(p['active'])): p for p in prods}
    crops = json.load(open('data/crops.json', encoding='utf-8'))
    cropkey = {c['name']: c['key'] for c in crops}
    added = merged = 0
    for r in rows:
        trade, active = pick(r,'trade'), pick(r,'active')
        if not trade or not active:
            continue
        k = norm(trade) + '|' + norm(basekey(active))
        p = bykey.get(k)
        if not p:
            p = {'id': 'p-' + hashlib.sha1(k.encode()).hexdigest()[:8], 'trade': str(trade).strip(),
                 'active': str(active).strip(), 'active_ar': (pick(r,'active_ar') or ''),
                 'form': (pick(r,'form') or ''), 'crops': [], 'srcs': ['rec2026'], 'n_crops': 0, 'crop_names': []}
            prods.append(p); bykey[k] = p; added += 1
        else:
            merged += 1
        crop = pick(r,'crop')
        if crop and not any(c['crop'] == crop and c.get('rate') == pick(r,'rate') for c in p['crops']):
            phi = pick(r,'phi')
            p['crops'].append({'crop': crop, 'crop_key': cropkey.get(crop, ''), 'pest': pick(r,'pest') or '',
                               'rate': pick(r,'rate') or '', 'phi': phi if isinstance(phi, int) else None,
                               'page': pick(r,'page'), 'src': 'rec2026', 'file': '', 'pdf_page': None})
        x = p.setdefault('x', {})
        for k2 in ('reg_no','company','group'):
            v = pick(r,k2)
            if v and not x.get(k2):
                x[k2] = str(v).strip()
        if 'rec2026' not in p['srcs']:
            p['srcs'].append('rec2026')
    for p in prods:
        p['n_crops'] = len({c['crop'] for c in p['crops']})
        p['crop_names'] = sorted({c['crop'] for c in p['crops']})
    prods.sort(key=lambda p: (-p['n_crops'], p['trade']))
    db['meta']['count'] = len(prods)
    db['meta']['updated_at'] = '2026-12-07'
    if 'rec2026' not in db['meta']['sources']:
        db['meta']['sources'].append('rec2026')
    json.dump(db, open('data/products.json','w',encoding='utf-8'), ensure_ascii=False, separators=(',',':'))
    print('rows', len(rows), '| new products', added, '| merged rows', merged, '| total', len(prods))

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '/downloads/rec-book-2026.json')
