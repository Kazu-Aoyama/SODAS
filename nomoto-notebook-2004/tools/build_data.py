import textx,re,json,os
F=textx.f
def ocr_paras(n):
    t=open(f'ocr/p{n}.txt').read()
    out=[]
    for b in re.split(r'\n\s*\n',t):
        s=' '.join(l.strip() for l in b.split('\n') if l.strip())
        s=re.sub(r'(?<=[^\x00-\x7f])\s+(?=[^\x00-\x7f])','',s)
        s=re.sub(r'\s+',' ',s).strip()
        if len(s)>=2: out.append(s)
    return out
D={k:textx.doc_pages(F(p)) for k,p in [('s','2b69391c'),('l','266b5ecd'),('a','63464f04'),('d','9831eff7'),('b','d185741d'),('c','c47e6c7c')]}
def pg(key,n,ocr=False):
    paras=ocr_paras(n) if ocr else D[key][n-1]
    return {'img':f'{key}{n:03d}','paras':paras,'ocr':ocr}
def pages(key,rng,ocr=False): return [pg(key,n,ocr) for n in rng]
secs=[]
def sec(id,part,title,pl,heads=None,note=None):
    secs.append({'id':id,'part':part,'title':title,'pages':pl,'heads':heads or [],'note':note})
def H(pl,pi,pj,t,lv=1): return {'p':pi,'q':pj,'t':t,'lv':lv}
# front
sec('front','前付','表紙・まえがき・目次',pages('s',[1,2,3,4,5]),[{'p':0,'q':0,'t':'表紙','lv':1},{'p':1,'q':0,'t':'最終講義（2003.3.5）','lv':1},{'p':2,'q':0,'t':'まえがき','lv':1},{'p':3,'q':0,'t':'目次','lv':1}])
sec('p1-0','第Ⅰ部 熱弾塑性問題への取り組み','第Ⅰ部 扉',pages('s',[7]))
sec('p1-1','第Ⅰ部 熱弾塑性問題への取り組み','１．熱弾塑性問題との出会いと研究',pages('s',[8,9,10]))
sec('p1-2','第Ⅰ部 熱弾塑性問題への取り組み','２．論文抜粋（熱弾塑性問題より）',pages('k',range(1,9),True),
    [{'p':0,'q':0,'t':'無限体内に存在する熱歪近傍の弾塑性解析 －固有歪の概念による3次元弾塑性解析（その1）－（日本造船学会論文集 第146号）','lv':1}],
    note='原資料の目次にある「熱弾塑性問題に関する研究（その１）〜（その５）」は，今回の資料には含まれていません（資料集の該当ページは「PDFファイル挿入」の指示のみ）。掲載論文は走査画像で，テキストは機械読み取り（OCR・未校正）です。')
sec('p1-3','第Ⅰ部 熱弾塑性問題への取り組み','３．溶接中の過渡現象のモデル化',pages('s',[13,14,15]))
sec('p2-0','第Ⅱ部 船体建造の熱加工と構造','第Ⅱ部 扉',pages('s',[16]))
sec('p2-1','第Ⅱ部 船体建造の熱加工と構造','１．造船における曲げ加工',pages('s',[17]))
lh=[]
L=pages('l',range(1,21))
for i,p in enumerate(L):
    for j,x in enumerate(p['paras']):
        if x in('まえがき','はじめに','参考文献') or x.startswith('撓鉄作業の今後') or x.startswith('撓鉄作業に関する曲げメカニズム') or x=='知識工学的手法' or x.startswith('多点プレスによる鋼板曲げ'):
            lh.append({'p':i,'q':j,'t':x,'lv':1})
sec('p2-2','第Ⅱ部 船体建造の熱加工と構造','２．線状加熱による厚板の曲げ加工シミュレータの開発',L,lh,note='「熱加工にともなう変形のシミュレーション（溶接学会誌）」を含む。')
sec('p2-3','第Ⅱ部 船体建造の熱加工と構造','３．構造工学から',pages('s',[20,21]))
K=pages('k',range(9,44),True)
sec('p2-4','第Ⅱ部 船体建造の熱加工と構造','４．論文抜粋（構造より）',K,[
 {'p':0,'q':0,'t':'防撓板の圧縮強度について（日本造船学会論文集 第141号）','lv':1},
 {'p':8,'q':0,'t':'防撓板の圧縮強度について（第2報）－溶接にともなう初期不良を有する防撓板－（第144号）','lv':1},
 {'p':17,'q':0,'t':'組合せ荷重を受ける平板の最終強度（第2報）－圧縮と水圧を受ける矩形板－（第146号）','lv':1},
 {'p':26,'q':0,'t':'組合せ荷重を受ける平板の最終強度（第3報）－圧縮と剪断を受ける矩形板－（第149号）','lv':1}],
 note='原資料の目次にある「組合せ荷重を受ける平板の最終強度（第１報）」は，今回の資料には含まれていません。掲載論文は走査画像で，テキストは機械読み取り（OCR・未校正）です。')
sec('p3-0','第Ⅲ部 造船CIMのためのシステム開発','第Ⅲ部 扉',pages('s',[22]))
A=pages('a',range(1,82))+[pg('d',1)]+pages('a',range(83,86))
ah=[]
for i,p in enumerate(A):
    for j,x in enumerate(p['paras']):
        if re.match(r'^[Ａ-Ｅ]．',x): ah.append({'p':i,'q':j,'t':x,'lv':1})
        elif x in('はじめに','あとがき') : ah.append({'p':i,'q':j,'t':x,'lv':2})
sec('p3-1','第Ⅲ部 造船CIMのためのシステム開発','１．私の造船CIM：「造船CIMのためのシステム開発（冊子）」より',A,ah)
B=pages('b',range(1,42))
bh=[]
for i,p in enumerate(B):
    ps=p['paras']
    for j,x in enumerate(ps):
        if re.match(r'^2\.\d$',x) and j+1<len(ps): bh.append({'p':i,'q':j,'t':x+' '+ps[j+1],'lv':1})
        elif re.match(r'^【\d+】',x) and len(x)<90: bh.append({'p':i,'q':j,'t':x,'lv':2})
sec('p3-2','第Ⅲ部 造船CIMのためのシステム開発','２．発表論文：「造船CIMのためのシステム開発（論文集）」より',B,bh)
C=pages('c',range(1,107))
ch=[]
for i,p in enumerate(C):
    ps=p['paras']
    for j,x in enumerate(ps):
        if re.search(r'年度研究室$',x): ch.append({'p':i,'q':j,'t':x,'lv':1})
        m=re.match(r'^（平成\s*([0-9０-９]+)\s*年度\s*(\S*論文|\S*試験)?',x)
        if m and j>0:
            kind=(m.group(2) or '').replace('博士課程入学試験','博士課程入学試験')
            ch.append({'p':i,'q':j-1,'t':(kind+'：' if kind else '')+ps[j-1],'lv':2})
sec('p3-3','第Ⅲ部 造船CIMのためのシステム開発','３．造船CIM関連の研究成果（卒論，修論，博論）',C,ch)
tot=sum(len(s['pages']) for s in secs)
json.dump({'secs':secs},open('data.json','w'),ensure_ascii=False)
print(len(secs),tot,os.path.getsize('data.json'))
for s in secs: print(s['id'],len(s['pages']),len(s['heads']))
