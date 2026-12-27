import json,sys
for id in sys.argv[1:]:
    E=json.load(open(f'episodes/{id}.json',encoding='utf8')); V={}
    for i,b in enumerate(E['beats']):
        for j,t in enumerate(b['say']):
            T=t.split(); d=.33*len(T)+.25; w=[[x,round(.05+k*.33,2),round(.35+k*.33,2)] for k,x in enumerate(T)]; ch=[dict(s=' '.join(T[k:k+3]).upper().rstrip('.,'),a=w[k][1]) for k in range(0,len(T),3)]; ch[0]['a']=0
            V[f'b{i}_{j}']=dict(who=E['voices'][f'b{i}_{j}'],dur=round(d,2),env=[.7]*int(d*60),words=w,say=t,chunks=ch)
    json.dump(V,open(f'out/{id}.voice.json','w'))
