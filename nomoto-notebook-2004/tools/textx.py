import subprocess,glob,re,sys,html
from xml.etree import ElementTree as ET
U='/mnt/user-data/uploads/'
def f(p): return glob.glob(U+p+'*.pdf')[0]
LIST=re.compile(r'^(【\d+】|[Ａ-Ｅ]．|\d+\.\d+$|（平成|平成\s*[0-9０-９]+\s*年度研究室|[０-９0-9]+\s*[．.)）]|・|◇|●|[(（][0-9０-９]+[)）]|[イロハニホ]）)')
def doc_pages(pdf):
    x=subprocess.run(['pdftotext','-bbox-layout',pdf,'-'],capture_output=True,text=True).stdout
    x=re.sub(r'<!DOCTYPE[^>]*>','',x); x=x.replace('xmlns="http://www.w3.org/1999/xhtml"','')
    root=ET.fromstring(x)
    pages=[]
    for pg in root.iter('page'):
        paras=[]
        for blk in pg.iter('block'):
            bx0=float(blk.get('xMin'));bx1=float(blk.get('xMax'))
            lines=[]
            for ln in blk.iter('line'):
                ws=list(ln.iter('word'))
                if not ws: continue
                t=''
                for i,w in enumerate(ws):
                    if i and (re.search(r'[A-Za-z0-9,.;:)]$',t) and re.match(r'[A-Za-z0-9(]',w.text or '')): t+=' '
                    t+=w.text or ''
                lines.append((float(ln.get('xMin')),float(ln.get('xMax')),float(ws[0].get('yMax'))-float(ws[0].get('yMin')),t))
            if not lines: continue
            fs=sorted(l[2] for l in lines)[len(lines)//2]
            cur='';prev=None
            for (x0,x1,h,t) in lines:
                brk=False
                if prev:
                    if x0-bx0>fs*0.6: brk=True
                    if prev[1]<bx1-fs*1.5: brk=True
                if LIST.match(t): brk=True
                if brk and cur: paras.append(cur);cur=''
                if cur and re.search(r'[A-Za-z0-9,.]$',cur) and re.match(r'[A-Za-z0-9]',t): cur+=' '
                cur+=t; prev=(x0,x1)
            if cur: paras.append(cur)
        pages.append(paras)
    return pages
if __name__=='__main__':
    P=doc_pages(f(sys.argv[1]))
    for x in P[int(sys.argv[2])-1]: print('¶',x[:70])
