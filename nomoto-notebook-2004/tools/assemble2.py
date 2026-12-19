import json,shutil,os
d=json.load(open('data3.json'))
h=open('template2.html').read().replace('/*__DATA__*/null',json.dumps(d,ensure_ascii=False).replace('</','<\\/'))
shutil.rmtree('site2',ignore_errors=True);os.makedirs('site2/p');os.makedirs('site2/f')
open('site2/index.html','w').write(h)
pg=set();fg=set()
for s in d['secs']:
    for it in s['items']:
        if it['t'] in('m','s'): pg.add(it['img'])
        if it['t']=='f': fg.add(it['id'])
for u in pg: shutil.copy(f'pages/{u}.webp',f'site2/p/{u}.webp')
for u in fg: shutil.copy(f'fig/{u}.webp',f'site2/f/{u}.webp')
print(len(pg),len(fg),os.path.getsize('site2/index.html'))
