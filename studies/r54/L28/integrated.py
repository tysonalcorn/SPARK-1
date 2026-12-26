"""Build the complete fixed vehicle model. Verify the keyed one and compare the isolated case change."""
from anchor import *
from collections import Counter
def check(k,S):
 print(k,len(S))
 assert all(q.isValid()and len(q.Solids())==1 for q in S.values())
 return dict(name=k,parts=len(S),gauges=2,shown=len(S)-2,valid=1,release=0)
V=unpack('S48')
D={r['part']for r in rows('delta')if r['action']=='remove'}
assert len(D)==44 and D<=V.keys()
A=[]
for name,p in [('locked','vehicle'),('inert','vehicle-fixed')]:
 H={k:q for k,q in V.items()if k not in D}
 T=unpack(name)
 assert not T.keys()&H.keys()
 H.update(T)
 if name=='inert':export(p,H)
 M=unpack(p)
 assert list(M)==list(H)
 A.append(check(p,M))
save('integrated',A)
W=rows('case-metal')
a=next(x for x in W if x['version']=='old')
b=next(x for x in W if x['version']=='lift')
A=[]
for src in ['mass','adverse']:
 for row in rows(src):
    if row['model']not in ['locked','limited','carrier']: continue
    m=float(row['kg'])
    v=m+float(b['delta_g'])/1000
    z=(m*float(row['z'])+(float(b['Z'])*float(b['g'])-float(a['Z'])*float(a['g']))/1000)/v
    A.append(dict(variant=row['model'],basis=row.get('basis',row.get('case')),kg=v,x=float(row['x'])*m/v,y=float(row['y'])*m/v,z=z,release=0))
save('case-change',A)
