"""Service gauges and site search. No certification from bounding volumes."""
from base import *
import numpy as np
# Both alternatives reuse the S48 stand. No change to vehicle outer width.
remove={'D_DC24','D_AM','D_AMends','D_DC24ends'}
cm={'Uarm':[-120,173,427,96,269.5,467],'Uarm_end':[96,173,427,185,269.5,467],
'Uyaw':[144,-331,328,215,-208,385],'Daux':[-215,-330,328,-144,-214,373]}
alt={'shared':{'D26':[-120,173,381,117,273,422],'D26_end':[117,173,381,185,273,422]},
'split':{'D26A':[-120,179,381,20,267,421.5],'D26B':[28,179,381,168,267,421.5]}}
def overlap(a,b):
 s=[min(a[i+3],b[i+3])-max(a[i],b[i])for i in range(3)]
 return math.prod(s)if min(s)>1e-5 else 0
out=[];obs={n:{k:v for k,v in edges(n).items()if k not in remove}for n in ['Sbody','overlay']}
ps=[]
for tag,data in alt.items():
 items=cm|data
 # Two Carling access reservations, each includes boots, insulated studs and 30 mm bend allowance.
 # Compare two pairs of ESX slots on split in independent rail banks.
 dims=[(31,130,72)]*2 if tag=='shared'else[(40,112,102)]*2
 for j,W in enumerate(dims):
    sites=[]
    for zone,lo,hi in [('U',[-216,-330,318],[240,-167,510]),('D',[-184,172,379],[235,276,520]),('tower',[-146,-146,270],[146,146,680])]:
        for w in [W,(W[1],W[0],W[2])]:
            blockers=np.array(list(obs['Sbody'].values())+list(obs['overlay'].values())+list(items.values()))
            s=tuple((q-l-a)//3+1 for q,l,a in zip(hi,lo,w))
            if min(s)<=0: continue
            used=np.zeros(s,bool)
            for b in blockers[np.all((blockers[:,:3]<hi)&(blockers[:,3:]>lo),axis=1)]:
                m=np.maximum(0,np.floor((b[:3]-lo-w)/3)+1).astype(int)
                n=np.minimum(s,np.ceil((b[3:]-lo)/3)).astype(int)
                if np.all(n>m):used[tuple(slice(i,k)for i,k in zip(m,n))]=1
            pick=np.argwhere(~used)
            if len(pick):
                p=(np.array(lo)+pick[0]*3).tolist()
                sites.append((zone,p+[v+h for v,h in zip(p,w)]))
    key='protect'+str(j)
    if sites:items[key]=sites[0][1]
    ps.append(dict(option=tag,item=key,static_zone=sites[0][0] if sites else 'none',facing_count=len(sites),box=raw(items[key]) if sites else ''))
 save('bay_'+tag,{k:box(b)for k,b in items.items()})
 for host,static in obs.items():
    for k,a in items.items():
        for step in [0,10,30,65,110,145,185,230]:
            b=a.copy()
            for i in [1,4]:b[i]+=step*(-1 if a[1]<0 else 1)
            # Terminal reserve moves with its converter. Lids removed only during servicing.
            hits={l:round(overlap(b,c),2)for l,c in (static|items).items()if l!=k and not(step and l.startswith(('U_fore_lid','U_aft_lid','D_fore_lid','D_aft_lid','tower_','U_M4shell','D_M4shell'))) and overlap(b,c)>0}
            out.append(dict(option=tag,host=host,item=k,step=step,bounds=raw(b),n=len(hits),nearby=' '.join(hits)))
write('places',ps);write('bay_access',out)
print(ps,flush=True)
physical=[]
for host,sceneobs in obs.items():
 v=scene(host)
 for r in out:
    if r['host']!=host:continue
    a=box(list(map(float,r['bounds'].split())))
    for k in r['nearby'].split():
        if k not in v:continue
        vol=sum(abs(t.Volume())for t in a.intersect(v[k]).Solids())
        physical.append(dict(option=r['option'],host=host,item=r['item'],step=r['step'],solid=k,overlap=vol))
 write('bay_cuts',physical)
 print(host,sum(t['overlap']>.0001 and t['step']==0 for t in physical),flush=True)
