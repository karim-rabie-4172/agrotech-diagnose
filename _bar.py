p = 'js/agro-topsearch.js'
s = open(p, encoding='utf-8').read()

# 1) لزق تحت الهيدر بالظبط من غير مسافة
a = """  function topOffset(gap){
    gap=gap||0;
    if(!hd) return gap;
    var b=hd.getBoundingClientRect().bottom;
    return b>4?Math.round(b)+4:gap;
  }"""
b = """  function topOffset(gap){
    gap=gap||0;
    if(!hd) return gap;
    var b=hd.getBoundingClientRect().bottom;
    return b>0?Math.round(b):gap;
  }"""
assert a in s
s = s.replace(a, b, 1)

# 2) الشريط الموحّد شفاف/زجاج خفيف
a2 = "+'.ats-wrap.fixed{position:fixed!important;inset-inline:0!important;top:var(--ats-top,0px)!important;margin:0!important;z-index:880!important;background:rgba(6,26,19,.9);-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px);box-shadow:0 10px 24px -18px rgba(0,0,0,.85)}'"
b2 = "+'.ats-wrap.fixed{position:fixed!important;inset-inline:0!important;top:var(--ats-top,0px)!important;margin:0!important;z-index:880!important;background:rgba(6,26,19,.26);-webkit-backdrop-filter:blur(14px) saturate(1.1);backdrop-filter:blur(14px) saturate(1.1);border-bottom:1px solid rgba(255,255,255,.14);box-shadow:0 10px 24px -20px rgba(0,0,0,.7)}'"
assert a2 in s
s = s.replace(a2, b2, 1)

a3 = "+'.ats-wrap.fixed .ats-card{background:rgba(4,20,14,.58)}'"
b3 = "+'.ats-wrap.fixed .ats-card{background:rgba(4,20,14,.22)}'"
assert a3 in s
s = s.replace(a3, b3, 1)

# 3) الشريط الموجود في الهيرو: نفس الشفافية والمسافة صفر
a4 = "el.style.cssText=base+';position:fixed!important;top:'+top+'px!important;left:12px!important;right:12px!important;width:auto!important;max-width:560px!important;margin:0 auto!important;z-index:880!important;box-shadow:0 12px 28px -18px rgba(0,0,0,.85)!important';"
b4 = "el.style.cssText=base+';position:fixed!important;top:'+top+'px!important;left:0!important;right:0!important;width:auto!important;max-width:none!important;margin:0!important;padding:6px 12px!important;border-radius:0!important;border:0!important;border-bottom:1px solid rgba(255,255,255,.14)!important;background:rgba(6,26,19,.26)!important;-webkit-backdrop-filter:blur(14px) saturate(1.1)!important;backdrop-filter:blur(14px) saturate(1.1)!important;z-index:880!important;box-shadow:0 10px 24px -20px rgba(0,0,0,.7)!important';"
assert a4 in s
s = s.replace(a4, b4, 1)

# المسافة صفر للشريط الموجود كمان
s = s.replace("      var top=topOffset(6);", "      var top=topOffset(0);", 1)

open(p, 'w', encoding='utf-8').write(s)
print('patched')
