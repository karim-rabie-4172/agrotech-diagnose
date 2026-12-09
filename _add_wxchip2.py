import glob
CHIP = '<a class="wx-btn" id="wx-chip" href="today.html?v=543"><span>طقس اليوم</span><b id="wx-chip-t">-</b></a>'
SCRIPT = '<script src="js/wx-chip.js?v=543" defer></script>'
OPEN = '<div class="nav-right">'
n=0; skipped=[]
for p in sorted(glob.glob('*.html')):
    if p=='index.html': continue
    s=open(p,encoding='utf-8').read()
    if 'wx-chip' in s: skipped.append(p); continue
    i=s.find(OPEN)
    if i<0: skipped.append(p); continue
    j=i+len(OPEN)
    s=s[:j]+'\n      '+CHIP+s[j:]
    if 'wx-chip.js' not in s:
        k=s.rfind('</body>')
        s=s[:k]+SCRIPT+'\n'+s[k:]
    open(p,'w',encoding='utf-8').write(s); n+=1
print('added',n,'skipped',len(skipped),skipped)
