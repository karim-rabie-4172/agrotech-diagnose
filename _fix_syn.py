import io
p = '_audit_cross_crop.py'
s = io.open(p, encoding='utf-8').read()
i = s.index('SYN = {')
j = s.index('def clean(p):', i)
NEW = """SYN = {
    # كلمات عائلة/مرادفات بتشاور على أكتر من محصول
    'brass': ['cabbage', 'cauliflower', 'broccoli', 'turnip', 'radish'],
    'cucurb': ['cucumber', 'melon-watermelon', 'zucchini', 'pumpkin'],
    'citrus': ['orange', 'lemon', 'mandarin', 'grapefruit'],
    'corn': ['maize'],
    'allium': ['onion', 'garlic'],
    'groundnut': ['peanut'],
    'sugar': ['sugarcane', 'sugarbeet'],
    'watermelon': ['melon-watermelon'],
    'melon': ['melon-watermelon'],
    'roselle': ['hibiscus'],
    'alfalfa': ['berseem'],
    'canola': ['canola'],
    'datepalm': ['datepalm'],
    'sweetpotato': ['sweetpotato'],
}

"""
s = s[:i] + NEW + s[j:]
io.open(p, 'w', encoding='utf-8').write(s)
print('synonym map tightened')
