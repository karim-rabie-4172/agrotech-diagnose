import io

p = 'crop.html'
s = io.open(p, encoding='utf-8').read()

o = "var WEEDS={}, CC={}, GROWTH=[], IMGW={};"
assert s.count(o) == 1
s = s.replace(o, "var WEEDS={}, CC={}, GROWTH=[], IMGW={}, HIDDENXC={};", 1)

o = ",jget2('data/img-widths.json?v=626').catch(function(){return {}})]).then(function(res){"
assert s.count(o) == 1
s = s.replace(o, ",jget2('data/img-widths.json?v=626').catch(function(){return {}}),jget2('data/hidden-crosscrop.json?v=626').catch(function(){return {}})]).then(function(res){", 1)

o = "ACTAR=res[4]||{}; IMGW=res[5]||{};"
assert s.count(o) == 1
s = s.replace(o, "ACTAR=res[4]||{}; IMGW=res[5]||{}; HIDDENXC=res[6]||{};", 1)

o = "ent = ent.filter(function(e){var p=e.img||e.img2||e.img3; if(!p) return false;"
assert s.count(o) == 1
s = s.replace(o, "ent = ent.filter(function(e){ return !HIDDENXC[key+'|'+e.id]; });\n    ent = ent.filter(function(e){var p=e.img||e.img2||e.img3; if(!p) return false;", 1)

io.open(p, 'w', encoding='utf-8').write(s)
print('crop.html skips cross-crop flagged entries')
