import json,re
d=json.load(open('data2.json'))
NEWH=re.compile(r'^(【\d+】|[Ａ-Ｅ]．|[0-9０-９]+[．.](?![0-9])|\d\.\d|はじめに|あとがき|まえがき|参考文献)')
def unbalanced(s): return s.count('（')+s.count('(')+s.count('「')>s.count('）')+s.count(')')+s.count('」')
for s in d['secs']:
    s['items']=[i for i in s['items'] if not (i['t']=='v' and len(i['texts'])<=1 and len(i['paths'])<=4)]
    its=s['items'];out=[]
    for it in its:
        if it['t']=='h' and out and out[-1]['t']=='h' and not NEWH.match(it['x']) and (unbalanced(out[-1]['x']) or re.search(r'(における|のための|の|と|を|に|：|:)$',out[-1]['x']) or it['x'].startswith(('「','より','1990','1993','1995','1996'))):
            out[-1]['x']+=it['x'];continue
        out.append(it)
    s['items']=out
    if s['id']=='front':
        seen=False
        for it in out:
            if it['t']=='h':
                if seen: it['t']='p'
                elif it['x']=='目次': seen=True
                elif it['x'] not in('まえがき',): it['t']='p';it['cv']=1
    for i,it in enumerate(out):
        if it['t']!='h': continue
        x=it['x'];lv=it.get('lv',1)
        if s['id']=='p3-1': lv=1 if re.match(r'^[Ａ-Ｅ]．',x) else 2
        if s['id']=='p3-2': lv=1 if re.match(r'^2\.\d',x) else 2
        if s['id']=='p3-3': lv=1 if '年度研究室' in x else 2
        if s['id'] in('p3-1','p3-2','p3-3','p2-2') and i<4 and not re.match(r'^([Ａ-Ｅ]．|2\.\d|【)',x) and ('私の造船CIM' in x or '論文集' in x and '2.' not in x[:3] or '線状加熱による厚板' in x or '研究成果' in x and '年度' not in x): it['t']='p';it['ttl']=1;continue
        it['lv']=lv
fr=d['secs'][0]['items'];inx=False;new=[]
for it in fr:
    if it['t']=='h' and it['x']=='目次': inx=True;new.append(it);continue
    if inx and it['t']=='p':
        x=re.sub(r'[.．…・‥]{3,}\s*[0-9０-９]*','',it['x'])
        x=re.sub(r'(?<=[^\x00-\x7f])\s+(?=[^\x00-\x7f])','',x).strip()
        if not x or re.fullmatch(r'[0-9０-９\s]+',x): continue
        x=re.sub(r'(?<=）)[0-9]+$','',x);it['x']=x;it['toc']=1
    new.append(it)
d['secs'][0]['items']=new
json.dump(d,open('data3.json','w'),ensure_ascii=False)
for s in d['secs']:
    h=[i for i in s['items'] if i['t']=='h']
    print(s['id'],len(h),' | '.join(('  ' if i.get('lv')==2 else '')+i['x'][:28] for i in h[:12]))
