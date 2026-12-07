import re,subprocess,sys,html
def words(pdf):
    out=subprocess.run(['pdftotext','-bbox',pdf,'-'],capture_output=True,text=True).stdout
    pages=re.split(r'<page ',out)[1:]
    res=[]
    for pi,pg in enumerate(pages):
        ws=re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>',pg)
        items=[(float(a),float(b),float(c),float(d),html.unescape(t)) for a,b,c,d,t in ws]
        lines={}
        for x0,y0,x1,y1,t in items:
            key=round(y0/6)
            lines.setdefault(key,[]).append((x0,t))
        page_lines=[]
        for k in sorted(lines):
            row=sorted(lines[k],key=lambda z:-z[0])
            txt=' '.join(t[::-1] for x,t in row)
            page_lines.append((k*6,txt))
        res.append(page_lines)
    return res
if __name__=='__main__':
    for pi,pl in enumerate(words(sys.argv[1])):
        print('== page',pi+1)
        for y,t in pl: print(t)
