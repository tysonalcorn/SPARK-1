"""Change-only comparisons. Conflicts are findings. No production assembly emitted."""
from shared import *
opt=option()
w={k:q for k,q in donor().items()if not omitted(k)}
w.update(opt)
dims={k:txtb(r)for k,r in ref.items()}
dims.update({r['id']:txtb(r)for r in read(D/'add.csv')})
def pairs(queries,query_dims,other,clear,mode):
    table=[]
    for k,q in queries.items():
        for name,v in other.items():
            if name in queries and name<=k:continue
            g=gap(query_dims[k],dims[name])
            if g>clear:continue
            vol=overlap(q,v)if g<=.00001 else 0
            dist=q.distance(v)if mode or name.endswith(('_sweep','_tire','_pilot','_cap'))else None
            if vol>.001:print('hit',k,name,round(vol,5),flush=True)
            table.append(dict(test=k,part=name,gap_box=round(g,5),gap_exact=''if dist==None else round(dist,6),
                              overlap_mm3=round(vol,7),intrudes='YES'if vol>.001 else 'no'))
    return table
rows=pairs(opt,dims,w,1.,False)
out('fit',rows)
print('overlay',len(w),'close',len(rows),'hits',sum(r['intrudes']=='YES'for r in rows),flush=True)
# Tool gauges. Staged access has only the subassembly in the check. All other hits are recorded.
tools={}
for s in (1,-1):
    for j,(x,z)in enumerate(stations):
        tools[side(s,'main'+str(j)+'_driver')]=orient(bar(x,z,220.5,325,7),s)
        tools[side(s,'main'+str(j)+'_socket')]=orient(bar(x,z,20,132.5,13.5).cut(bar(x,z,106,133,10.6)),s)
    for j,x in enumerate(casters):
        for i,x2 in enumerate([x-16,x+16]):
            tools[side(s,'caster'+str(j)+str(i)+'_head')]=orient(bar(x2,155,207.6,290,10).cut(bar(x2,155,206,216,7.6)),s)
            tools[side(s,'caster'+str(j)+str(i)+'_socket')]=orient(bar(x2,155,20,133.4,10).cut(bar(x2,155,115,135,7.6)),s)
    for x in (-45,29):
        for z in (48,93):
            tools[side(s,'wheel_'+str(x)+'_'+str(z))]=orient(bar(x,z,70,190,6.6),s)
dims.update({k:bounds(q)for k,q in tools.items()})
r=pairs(tools,dims,w,0,False)
out('tools',r)
print('tools',len(tools),'paths blocked',len(set(x['test']for x in r if x['intrudes']=='YES')),flush=True)
