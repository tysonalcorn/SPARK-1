"""Only changed service hardware. No transfer approval."""
from base import *
def reimport(k):
 s=cq.importers.importStep(str(P/(k+'.step'))).val().Solids()
 return dict(zip([r['id']for r in read(O/(k+'.csv'))],s,strict=True))
items=reimport('installed')|reimport('protected')
v=scene('overlay');jig=scene('jig')
rem={t['id']for t in read(O/'host_subtractions.csv')if t['host']=='overlay'}
b=edges('overlay')
results=[];hits=[]
for side in 'DU':
 d=side=='D'
 mover={k:s for k,s in items.items() if k.startswith(tuple(side+'_'+f for f in ['out','guard','fixed','source_tip','lock','mount','back','chg','foot']))or(d and k.startswith(('charge','foot')))}
 obs={k:t for k,t in v.items()if k not in rem and not k.startswith((side+'_M3',side+'_bridge',side+'_pad',side+'_latch',side+'_M4shell',side+'_aft_lid',side+'_fore_lid')) and not(k=='U_XT60' and not d)}
 obs.update({k:t for k,t in jig.items()if k.startswith(side+'_')})
 obs.update(reimport('bay_shared'))
 for k,t in obs.items():
    if k not in b:b[k]=bb(t)
 center=(31.5,220 if d else -250,211)
 for yaw,dx,roll,pitch,dz in [(0,0,0,0,1.45),(-1,-1.25,-.25,-.1,1.1),(-1,-1.25,.25,-.1,1.8),(1,1.25,.25,.1,1.1),(1,1.25,-.25,.1,1.8)]:
    posed={}
    for k,t in mover.items():
        for axis,angle in ((1,roll),(0,pitch),(2,yaw)):
            if angle:t=t.rotate(center,tuple(center[j]+int(j==axis)for j in range(3)),angle)
        posed[k]=t.translate((dx,0,dz))
    for mm in [0,10,30,75,150,240,320]:
        row=dict(side=side,yaw=yaw,dx=dx,roll=roll,pitch=pitch,dz=dz,mm=mm);x=0;i=len(hits)
        for k,s in posed.items():
            t=s.translate((0,mm if d else -mm,0));p=bb(t)
            for l,q in obs.items():
                if not near(p,b[l]):continue
                x+=1
                a=sum(abs(h.Volume())for h in t.intersect(q).Solids())
                if a>.0001:hits.append(row|dict(key=k,other=l,vol=a))
        results.append(row|dict(parts=len(mover),fixed=len(obs),booleans=x,overlap=len(hits)-i))
 write('transport',results)
 if hits:write('transport_conflicts',hits)
 print(side,len(hits),flush=True)
