import pymupdf,glob,re,json,os,io
from PIL import Image
import numpy as np
U='/mnt/user-data/uploads/'
LIST=re.compile(r'^(【\d+】|[Ａ-Ｅ]．|\d+\.\d+$|（平成|平成\s*[0-9０-９]+\s*年度研究室|[０-９0-9]+\s*[．.)）]|・|◇|●|■|□|[(（][0-9０-９a-zA-Zａ-ｚ]+[)）]|[イロハニホヘト][）)]|[①-⑳])')
def rect_union(a,b): return pymupdf.Rect(min(a.x0,b.x0),min(a.y0,b.y0),max(a.x1,b.x1),max(a.y1,b.y1))
def near(a,b,g):
    return not (a.x1+g<b.x0 or b.x1+g<a.x0 or a.y1+g<b.y0 or b.y1+g<a.y0)
def merge(rs,g):
    rs=[pymupdf.Rect(r) for r in rs]
    ch=True
    while ch:
        ch=False;out=[]
        for r in rs:
            for i,o in enumerate(out):
                if near(r,o,g): out[i]=rect_union(o,r);ch=True;break
            else: out.append(r)
        rs=out
    return rs
def figregions(p):
    R=[];I=[]
    for i in p.get_image_info():
        r=pymupdf.Rect(i['bbox'])&p.rect
        if r.width>8 and r.height>8: R.append(r);I.append(r)
    D=[];p._dr=[]
    for d in p.get_drawings():
        r=pymupdf.Rect(d['rect'])
        if r.width<1.5 and r.height<1.5: continue
        fill=d.get('fill');col=d.get('color')
        if col is None and fill is not None and min(fill)>0.95: continue  # invisible white backgrounds
        R.append(r);D.append(r);p._dr.append(d)
    R=merge(R,14)
    page_area=p.rect.width*p.rect.height
    out=[]
    for r in R:
        if r.width*r.height>0.85*page_area: continue  # page frame
        if r.height<6: continue
        if r.width<20 and r.height<20: continue
        hasimg=any(not (r&i).is_empty for i in I)
        inner=[d for d in D if d in r+(-1,-1,1,1)]
        # drawings that are not part of the outer frame
        def isframe(d):
            thin=d.width<2.5 or d.height<2.5
            onedge=abs(d.x0-r.x0)<3 or abs(d.x1-r.x1)<3 or abs(d.y0-r.y0)<3 or abs(d.y1-r.y1)<3
            big=d.width>0.9*r.width and d.height>0.9*r.height
            return big or (thin and onedge)
        nonframe=[d for d in inner if not isframe(d)]
        out.append((r,hasimg,len(nonframe)))
    return out
def is_head(spans):
    s=spans[0]
    return ('Gothic' in s['font'] or 'Maru' in s['font']) and s['size']>=11.4
def page_items(key,pn,doc,figdir='fig'):
    p=doc[pn-1]
    FR=figregions(p)
    d=p.get_text('dict')
    blocks=[b for b in d['blocks'] if b['type']==0]
    items=[];used=set()
    figs=[]
    for (f0,hasimg,nnf) in FR:
        inside=[]
        for bi,b in enumerate(blocks):
            if bi in used: continue
            br=pymupdf.Rect(b['bbox']);inter=br&(f0+(-6,-6,6,6))
            if not inter.is_empty and inter.width*inter.height>0.8*br.width*br.height: inside.append(bi)
        chars=sum(len(s['text'].strip()) for bi in inside for l in blocks[bi]['lines'] for s in l['spans'])
        if not hasimg and nnf<=4 and chars>=30:
            # boxed text (slide / frame): keep as positioned text
            fb=pymupdf.Rect(f0)
            for bi in inside: fb=rect_union(fb,pymupdf.Rect(blocks[bi]['bbox']))
            fb=fb+(-6,-4,6,4)
            W,H=fb.width,fb.height
            out=[]
            for bi in inside:
                for l in blocks[bi]['lines']:
                    sp=[s for s in l['spans'] if s['text'].strip()]
                    if not sp: continue
                    t=''.join(s['text'] for s in l['spans']).strip()
                    t=re.sub(r'(?<=[^\x00-\x7f]) +(?=[^\x00-\x7f])','',t)
                    x0,y0=l['bbox'][0],l['bbox'][1]
                    out.append([round((x0-fb.x0)/W*100,2),round((y0-fb.y0)/H*100,2),round(sp[0]['size'],1),t,1 if ('Gothic' in sp[0]['font'] or 'Arial' in sp[0]['font'] or 'Maru' in sp[0]['font']) else 0])
            used.update(inside)
            items.append({'y':f0.y0,'x':f0.x0,'t':'b','w':round(W,1),'h':round(H,1),'parts':out,'frame':[round(v,1) for v in ((f0.x0-fb.x0),(f0.y0-fb.y0),f0.width,f0.height)]})
            continue
        f=pymupdf.Rect(f0)
        for bi in inside: f=rect_union(f,pymupdf.Rect(blocks[bi]['bbox']))
        used.update(inside)
        if not hasimg:
            fb=f+(-4,-4,4,4)
            def P(pt): return f'{pt.x-fb.x0:.1f},{pt.y-fb.y0:.1f}'
            paths=[]
            for dr in p._dr:
                if not pymupdf.Rect(dr['rect']).intersects(fb): continue
                dd=''
                for itm in dr['items']:
                    op=itm[0]
                    if op=='l': dd+=f'M{P(itm[1])}L{P(itm[2])}'
                    elif op=='c': dd+=f'M{P(itm[1])}C{P(itm[2])} {P(itm[3])} {P(itm[4])}'
                    elif op=='re':
                        r=itm[1];dd+=f'M{P(r.tl)}L{P(r.tr)}L{P(r.br)}L{P(r.bl)}Z'
                    elif op=='qu':
                        q=itm[1];dd+=f'M{P(q.ul)}L{P(q.ur)}L{P(q.lr)}L{P(q.ll)}Z'
                if dr.get('closePath'): dd+='Z'
                def col(c): return 'none' if c is None else '#%02x%02x%02x'%tuple(int(v*255) for v in c[:3])
                paths.append([dd,col(dr.get('color')) if dr['type'] in('s','fs') else 'none',col(dr.get('fill')) if dr['type'] in('f','fs') else 'none',round(dr.get('width') or 1,2)])
            texts=[]
            for bi in inside:
                for l in blocks[bi]['lines']:
                    for sp in l['spans']:
                        t=sp['text']
                        if not t.strip(): continue
                        x,y=sp['origin']
                        g=1 if ('Gothic' in sp['font'] or 'Arial' in sp['font'] or 'Maru' in sp['font'] or 'Helvetica' in sp['font']) else 0
                        wdir=l.get('dir',(1,0))
                        texts.append([round(x-fb.x0,1),round(y-fb.y0,1),round(sp['size'],1),t,g,round(sp['bbox'][2]-sp['bbox'][0],1),0 if abs(wdir[1])<0.5 else 1])
            items.append({'y':fb.y0,'x':fb.x0,'t':'v','w':round(fb.width,1),'h':round(fb.height,1),'paths':paths,'texts':texts})
            continue
        figs.append(f)
    figs=merge(figs,6)
    for k,f in enumerate(figs):
        f=(f+(-4,-4,4,4))&p.rect
        fid=f'{key[:2]}{pn:03d}_{k}'
        pix=p.get_pixmap(clip=f,dpi=150)
        im=Image.open(io.BytesIO(pix.tobytes('png'))).convert('RGB')
        a=np.asarray(im.resize((max(1,im.width//4),max(1,im.height//4)))).astype(int)
        if (a.max(2)-a.min(2)).max()<30: im=im.convert('L')
        im.save(f'{figdir}/{fid}.webp','WEBP',quality=70)
        items.append({'y':f.y0,'x':f.x0,'t':'f','id':fid,'w':im.width,'h':im.height})
    for bi,b in enumerate(blocks):
        if bi in used: continue
        br=pymupdf.Rect(b['bbox'])
        lines=[]
        for l in b['lines']:
            sp=[s for s in l['spans'] if s['text'].strip()]
            if not sp: continue
            t=''
            for s in sp:
                x=s['text']
                if t and re.search(r'[A-Za-z0-9,.;:)]$',t) and re.match(r'[A-Za-z0-9(]',x.lstrip()) and not t.endswith(' '): t+=' '
                t+=x
            t=re.sub(r'(?<=[^\x00-\x7f]) +(?=[^\x00-\x7f])','',t.strip())
            t=re.sub(r' {2,}',' ',t)
            lines.append((l['bbox'][0],l['bbox'][2],sp[0]['size'],t,is_head(sp)))
        if not lines: continue
        fs=sorted(x[2] for x in lines)[len(lines)//2]
        cur=None;prev=None;hist=[]
        def flush():
            if cur: items.append({'y':cur[1],'x':br.x0,'t':cur[0],'x_':cur[2]})
        for (x0,x1,sz,t,hd) in lines:
            kind='h' if hd and len(t)<70 else 'p'
            brk=cur is None or kind=='h' or cur[0]=='h'
            if prev:
                if x0-br.x0>fs*0.6 and not (cur and cur[3] and x0-br.x0<fs*3.5): brk=True
                edge=max(h[1] for h in hist[-2:]) if len(hist)>=2 else max(prev[1],x1)
                if prev[1]<edge-fs*1.5: brk=True
            if LIST.match(t): brk=True
            if brk:
                flush(); cur=[kind,br.y0+len(items)*0.001,t,bool(LIST.match(t))]
            else:
                if re.search(r'[A-Za-z0-9,.]$',cur[2]) and re.match(r'[A-Za-z0-9]',t): cur[2]+=' '
                cur[2]+=t
            prev=(x0,x1);hist.append(prev)
        flush()
    # order: by y, but keep block internal order (blocks appear in stream order)
    items.sort(key=lambda it:(round(it['y']/4),it['x']))
    out=[]
    for it in items:
        if it['t']=='f': out.append({'t':'f','id':it['id'],'w':it['w'],'h':it['h']})
        elif it['t'] in('b','v'): out.append({k:v for k,v in it.items() if k not in('y','x')})
        else:
            x=it['x_'].strip()
            if re.fullmatch(r'[-－ー]?\s*\d+\s*[-－ー]?',x): continue  # page numbers
            out.append({'t':it['t'],'x':x})
    return out
if __name__=='__main__':
    import sys
    key,pn=sys.argv[1],int(sys.argv[2])
    doc=pymupdf.open(glob.glob(U+key+'*.pdf')[0])
    for it in page_items(key,pn,doc,'fig'):
        print(it['t'],str(it.get('x') or it.get('id') or it.get('lines'))[:150])
