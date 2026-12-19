import pymupdf,glob,re,json,os,warnings
warnings.filterwarnings('ignore')
from ext2 import page_items,U
from build_data import ocr_paras
docs={}
def doc(k):
    if k not in docs: docs[k]=pymupdf.open(glob.glob(U+k+'*.pdf')[0])
    return docs[k]
KEY={'s':'2b69391c','l':'266b5ecd','a':'63464f04','d':'9831eff7','b':'d185741d','c':'c47e6c7c'}
G=[0]
END=re.compile(r'[。」』）)．.！？!?:：]$')
def text_pages(key,rng):
    st=[]
    for n in rng:
        G[0]+=1
        its=page_items(KEY[key],n,doc(KEY[key]))
        if st and its and its[0]['t']=='p':
            # continuation of previous paragraph across page break
            last=next((i for i in range(len(st)-1,-1,-1) if st[i]['t']!='m'),None)
            if last is not None and st[last]['t']=='p' and not END.search(st[last]['x']) and not re.match(r'^(【|[Ａ-Ｅ]．|[0-9０-９]+[．.]|（平成)',its[0]['x']):
                st[last]['x']+=its[0]['x']; its=its[1:]
        st.append({'t':'m','g':G[0],'img':f'{key}{n:03d}'})
        st+=its
    return st
def scan_pages(rng):
    st=[]
    for n in rng:
        G[0]+=1
        st.append({'t':'m','g':G[0],'img':f'k{n:03d}','scan':1})
        st.append({'t':'s','img':f'k{n:03d}','ocr':ocr_paras(n)})
    return st
secs=[]
def sec(id,part,title,items,note=None,extra_heads=None):
    secs.append({'id':id,'part':part,'title':title,'items':items,'note':note})
sec('front','前付','表紙・まえがき・目次',text_pages('s',[1,2,3,4,5]))
P1='第Ⅰ部 熱弾塑性問題への取り組み';P2='第Ⅱ部 船体建造の熱加工と構造';P3='第Ⅲ部 造船CIMのためのシステム開発'
sec('p1-1',P1,'１．熱弾塑性問題との出会いと研究',text_pages('s',[8,9,10]))
k1=scan_pages(range(1,9));k1.insert(0,{'t':'h','x':'無限体内に存在する熱歪近傍の弾塑性解析 －固有歪の概念による3次元弾塑性解析（その1）－（日本造船学会論文集 第146号）'})
sec('p1-2',P1,'２．論文抜粋（熱弾塑性問題より）',k1,note='原資料の目次にある「熱弾塑性問題に関する研究（その１）〜（その５）」は，今回の資料には含まれていません（資料集の該当ページは「PDFファイル挿入」の指示のみ）。掲載論文は印刷物の走査画像のため紙面のまま掲載し，機械読み取り（OCR・未校正）のテキストを各ページの下に添えています。')
sec('p1-3',P1,'３．溶接中の過渡現象のモデル化',text_pages('s',[13,14,15]))
sec('p2-1',P2,'１．造船における曲げ加工',text_pages('s',[17]))
sec('p2-2',P2,'２．線状加熱による厚板の曲げ加工シミュレータの開発',text_pages('l',range(1,21)),note='「熱加工にともなう変形のシミュレーション（溶接学会誌）」を含む。')
sec('p2-3',P2,'３．構造工学から',text_pages('s',[20,21]))
K=scan_pages(range(9,44))
titles={9:'防撓板の圧縮強度について（日本造船学会論文集 第141号）',17:'防撓板の圧縮強度について（第2報）－溶接にともなう初期不良を有する防撓板－（第144号）',26:'組合せ荷重を受ける平板の最終強度（第2報）－圧縮と水圧を受ける矩形板－（第146号）',35:'組合せ荷重を受ける平板の最終強度（第3報）－圧縮と剪断を受ける矩形板－（第149号）'}
K2=[]
for it in K:
    if it['t']=='m':
        n=int(it['img'][1:])
        if n in titles: K2.append({'t':'h','x':titles[n]})
    K2.append(it)
sec('p2-4',P2,'４．論文抜粋（構造より）',K2,note='原資料の目次にある「組合せ荷重を受ける平板の最終強度（第１報）」は，今回の資料には含まれていません。掲載論文は印刷物の走査画像のため紙面のまま掲載し，機械読み取り（OCR・未校正）のテキストを各ページの下に添えています。')
A=text_pages('a',range(1,82))
G[0]+=0
A+=text_pages('d',[1])+text_pages('a',range(83,86))
sec('p3-1',P3,'１．私の造船CIM：「造船CIMのためのシステム開発（冊子）」より',A)
sec('p3-2',P3,'２．発表論文：「造船CIMのためのシステム開発（論文集）」より',text_pages('b',range(1,42)))
sec('p3-3',P3,'３．造船CIM関連の研究成果（卒論，修論，博論）',text_pages('c',range(1,107)))
# promote headings
for s in secs:
    its=s['items']
    for i,it in enumerate(its):
        if it['t']=='p':
            x=it['x']
            if re.match(r'^【\d+】',x) and len(x)<90 or re.match(r'^[Ａ-Ｅ]．',x) and len(x)<70 or re.search(r'年度研究室$',x) and len(x)<20: it['t']='h'
            if re.match(r'^2\.\d$',x): it['t']='h'
        if it['t']=='p' and re.match(r'^（平成\s*[0-9０-９]+\s*年度',it['x']):
            j=i-1
            while j>=0 and its[j]['t']=='m': j-=1
            if j>=0 and its[j]['t'] in('p','h') and len(its[j]['x'])<90: its[j]['t']='h';its[j]['lv']=2
TOT=G[0]
json.dump({'secs':secs,'tot':TOT},open('data2.json','w'),ensure_ascii=False)
print(TOT,os.path.getsize('data2.json'),len(os.listdir('fig')))
for s in secs: print(s['id'],sum(1 for i in s['items'] if i['t']=='h'),sum(1 for i in s['items'] if i['t']=='f'))
