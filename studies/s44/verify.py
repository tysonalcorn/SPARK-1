from model import *
pairs=[];obs=dict(R)
for k,v in N.items():
    a=hits(v,k,obs,'new',pairs)
    if a:print(k,a,flush=True)
    obs[k]=v
print('records',len(obs),'new',len(N),'tests',len(pairs),'mass',sum(r['g']for r in meta.values()),flush=True)
outcsv('installed',pairs)
outcsv('added',list(meta.values()))

