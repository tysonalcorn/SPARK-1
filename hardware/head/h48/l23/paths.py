"""Check all delta interfaces in both assemblies, sampled withdrawal and G44 delivered snapshots."""
from neck import *
rows=[];tools=[];logs=[];summary=[]
def detect(op,key,q,obs,detail=False):
    hits=[];n=0;d=999;c=''
    for k,x in obs.items():
        if k==key:continue
        if not overlap(bb(q),bb(x)):continue
        n+=1
        y=vol(q.intersect(x))
        if y>.0001:hits.append((k,round(y,5)))
        if detail:rows.append(dict(operation=op,key=key,obstacle=k,common_mm3=y,release=0))
    r=dict(operation=op,key=key,considered=len(obs),broad=n,clashes=len(hits),details=str(hits),release=0)
    logs.append(r)
    if hits and detail:print('clash',op,key,hits)
    return r
N=unpack('kit')
m={i['id']:i for i in csv.DictReader(open('mass.csv'))}
for name in ['bench','joint']:
    D=unpack(name)
    D.update(read('rear' if name=='bench' else 'rotary'))
    altered={k:q for k,q in D.items()if k in N or (name=='bench'and rear(k))}
    for k,q in altered.items():detect(name,k,q,D,True)
    save('interfaces',rows)
    for i,z in product(range(4),[901,916]):
        k=('J23_low'if z==901 else 'J23_high')+str(i)
        for tool,q in [('head',cx(149.1,165.1,0,z,3.6)),('extension',cx(149.1,232,0,z,3)),('grip',cx(232,322,0,z,14))]:
            tools.append(detect(name+' '+tool,k,rz(q,at(i)),D))
    save('tools',tools)
    print(name,'tools',sum(x['clashes']for x in tools))
    # Each shell lifts off its flat receiver radially with screws withdrawn.
    # Service order 0,2 first then 1,3. At shoulder side the unswept S44 frame remains a constraint.
    for i in [0,2,1,3]:
        for h in ('low','high'):D.pop('J23_'+h+str(i))
        k='J23_shell'+str(i);q=D.pop(k)
        c,s=next(station(1,n=1,phase=at(i)))
        near={j:w for j,w in D.items() if bb(w)[5]>893.99 and bb(w)[2]<978.41}
        steps=[.1,.25,.5,1,2,4,8,12,15,20,25,30,40,50,60,75,90,105,120,140,160,180,200]
        for d in steps:
            r=detect(name+' retract '+str(d),k,q.translate((d*c,d*s,0)),near)
            other=[j for j,w in near.items()if j in m and overlap(bb(q.translate((d*c,d*s,0))),bb(w))]
            summary.append(r|dict(travel=d,assembly=name))
        print(name,k,next((r['travel']for r in summary if r['key']==k and r['assembly']==name and r['clashes']),'clear'))
        save('service',summary);save('diagnostic',logs)
G=Path(sys.argv[1])
hashes=[];pairs=[]
for f in sorted(list(G.glob('view_*.brep'))+list(G.glob('revised_*.brep'))):
    p=f.with_suffix('.csv')
    hashes.append(dict(file=f.name,sha256=sha(f.read_bytes()),index=sha(p.read_bytes()),release=0))
    R=list(csv.DictReader(p.open()))
    A=iter(cq.Shape.importBrep(str(f)).Solids())
    obs={r['id']+'_'+str(i):next(A)for r in R for i in range(int(r['solids']))}
    assert next(A,None)is None
    for k,q in N.items():pairs.append(detect(f.stem,k,q,obs))
    del obs
save('G44-digests',hashes);save('G44-match',pairs)
print('G44',len(pairs),sum(r['clashes']for r in pairs))
