#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""لون ثابت لكل محصول — يُستخدم في شارة المحصول وفي فلتر المحاصيل."""

BASE = {
    'طماطم': '#d32f2f',
    'بطاطس': '#a1724a',
    'قمح': '#d4a017',
    'أرز': '#7cb342',
    'ذرة': '#f2c200',
    'موالح': '#f57c00',
    'مانجو': '#e0a800',
    'عنب': '#7b1fa2',
    'فراولة': '#e91e63',
    'فلفل': '#b71c1c',
    'باذنجان': '#4a148c',
    'خيار': '#2e7d32',
    'كنتالوب': '#558b2f',
    'بطيخ': '#388e3c',
    'قصب': '#1b5e20',
    'بنجر': '#8e244d',
    'خس': '#6b8e23',
    'كرنب': '#5c7a1e',
    'فول': '#2e6e63',
    'فاصوليا': '#35786c',
    'صويا': '#276b60',
    'تفاح': '#d4646f',
    'خوخ': '#cf6b6b',
    'كمثرى': '#c8a13a',
    'بصل': '#8d6e63',
    'ثوم': '#9e9d24',
    'بامية': '#4e7c33',
    'سمسم': '#a1887f',
    'حمص': '#b08d3f',
    'عدس': '#7d6b3f',
    'شاي': '#33691e',
    'قطن': '#8d8d8d',
    'موز': '#c9a227',
    'نخيل': '#7a5c2e',
    'زيتون': '#556b2f',
    'ليمون': '#c9b400',
    'جوافة': '#c2185b',
    'رمان': '#9b1b30',
}
DEFAULT = '#0b2e22'


def _lum(hexc):
    r, g, b = (int(hexc[i:i + 2], 16) / 255 for i in (1, 3, 5))
    f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def contrast_white(hexc):
    return 1.05 / (_lum(hexc) + 0.05)


def badge(crop):
    """اللون النهائي للشارة: نفس درجة اللون بس مظلّلة لحد تباين 4.5 مع النص الأبيض."""
    base = BASE.get((crop or '').strip(), DEFAULT)
    r, g, b = (int(base[i:i + 2], 16) for i in (1, 3, 5))
    k = 1.0
    out = base
    while k > 0.15:
        cur = '#%02x%02x%02x' % (int(r * k), int(g * k), int(b * k))
        if contrast_white(cur) >= 4.5:
            out = cur
            break
        k -= 0.02
    return out


if __name__ == '__main__':
    for c in BASE:
        print(c, BASE[c], badge(c), round(contrast_white(badge(c)), 2))
    print('افتراضي', badge('غير معروف'), round(contrast_white(badge('غير معروف')), 2))
