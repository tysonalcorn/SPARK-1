"""S50-A independent compact caster and body replay, mm. Run beside mount.py."""
from mount import *
from math import asin,degrees,hypot
F=Path('../S50/studies/s50/out')
host,U=hostAndYaw()
for k in ids(F/'retired.csv')+['S25_dummy','D24_exclusion']:del host[k]
if (F/'S50A.zip').exists():new=cad(F/'additions.zip')
else:new=dict(zip((F/'order.txt').read_text().splitlines(),cq.Shape.importBrep(str(F/'assembly.brep')).Solids(),strict=True))
V=host|new
assert len(new)==54 and len(V)==2345
if (F/'S50A.zip').exists():
 old=cad(F/'S50A.zip')
 assert V.keys()==old.keys()
 bad=[k for k in V if not valid(V[k],old[k])]
 print('original IDs matched',len(V),'different bounds or volume',bad[:10])
 assert not bad
B={k:bb(v)for k,v in V.items()}
bound={}
def clashes(q,K,model=V):
 a=bb(q);hits=[];count=0
 for k in sorted(K):
  target=model[k]
  if id(target) not in bound or bound[id(target)][0] is not target:bound[id(target)]=target,B[k] if target is V.get(k) else bb(target)
  if near(a,bound[id(target)][1]):
   count+=1
   if common(q,model[k])>.0001:hits.append(k)
 return count,hits
print('body',len(B),'outer mm',*(round(max(x[i+3] for x in B.values())-min(x[i]for x in B.values()),5)for i in (1,0,2)))
def test(add,A):
 n=0;h=[]
 for k,q in add.items():
  B[k]=bb(q)
  m,t=clashes(q,A,A);n+=m;h+=t;A[k]=q
 print('placements, checks, hits',len(A),n,h[:8])
 assert not h
test(new,host.copy())
test(U,{k:v for k,v in V.items()if k not in {r['id']for r in rows(L/'increment.csv')if r['action']=='remove'}})
T=Path('../EE52/hardware/electrical/ee52')
D={r['id']:t for name in ['modules','relief'] for r,t in zip(rows(T/'tables'/(name+'.csv')),cq.importers.importStep(str(T/(name+'.step'))).val().Solids(),strict=True)}
adjust=rows(F/'E52-overlay.csv')
test({r['id']:D[r['id']]for r in adjust if r['action']=='insert'},{k:v for k,v in V.items()if k not in {r['id']for r in adjust if r['action']=='retire'}})
for s,w in ((1,'L'),(-1,'R')):
 a='V50'+w+'_';P={k:q for k,q in new.items()if k.startswith(a)}
 center=(-202,s*197,0);pivot=(-202,s*197,1)
 print(w,'outer radius relative to bracket')
 for r in [hypot(29.36875+38.1,15.875),70.5,70.8,72]:
  g=cyl(*center,r,81);d=P[a+'angle']
  print('sweep r, gap, common',round(r,5),round(g.distance(d),6),round(common(g,d),5))
 for deg in [90,90-degrees(asin(15.875/hypot(67.46875,15.875)))]:
  wheel=P[a+'tire'].rotate(center,pivot,s*deg)
  print('tread angle and gap',round(deg,4),round(wheel.distance(P[a+'angle']),6))
 for ang in (0,180):
  moved={k:(q.rotate(center,pivot,ang) if k.split('_')[1]in 'tire wheel axle bearing bridge yoke0 yoke1'.split()else q) for k,q in P.items()}
  clear=[];upper=[]
  for j in range(4):
   k=a+'hex'+str(j);x,y,_,u,v,_=B[k];x=(x+u)/2;y=(y+v)/2
   tool=cyl(x,y,0,9.25,99.975)
   if not clashes(tool,set(moved)-{k},moved)[1]:clear.append(j)
   upper+=clashes(cyl(x,y,125.425,9.25,92),host)[1]
  print('fork angle, lower socket clear indices, late top obstructions',ang,clear,sorted(set(upper))[:4])
 wall=V[w+'wall']
 for theta,dx in ((0,0),(.1,.05),(.125,0),(.13,0),(0,.15)):
  ang=P[a+'angle'].rotate((-202,0,69),(-202,-1,69),theta).translate((dx,0,0))
  print('clock deg, X shift, full angle vs wall mm3',theta,dx,round(common(ang,wall),6))
 covers={'W9_'+w+'_tail_door','W9_'+w+'_heel_tab'}|{k for k in V if k.startswith('P9_'+w+'_tail0')}
 for t in [0.25,1.,3.,6.,12.,42.,120.,240.]:
  assert not any(clashes(V[k].translate((0,s*t,0)),V.keys()-covers)[1] for k in sorted(covers))
 for size in [3.15,5]:
  h=[]
  for k in sorted(covers):
   if k.endswith('captive'):
    x,y,z,u,v,f=B[k]
    tool=cq.Solid.makeCylinder(size,96,((x+u)/2,s*272.4,f-2.75),(0,s,0))
    h+=clashes(tool,V.keys()-{k})[1]
  print('tail driver radius and hits',size,h)
 other=V.keys()-covers-P.keys()-{j for j in V if j.startswith('G'+w+'_st')}
 h=[];n=0
 for k,q in P.items():
  x,y,z,u,v,f=B[k]
  box=cq.Solid.makeBox(u-x,v-y+215-3.1,f-z,(x,y+(3.1 if s>0 else -215),z))
  c,m=clashes(box,other);n+=c;h+=m
 print('swept part boxes per side, candidate pairs and hits',len(P),n,sorted(set(h)))
 for t in [0,.15,1.5,2.94,3.1]:
  print('withdrawal, contact to wall gap mm',t,round(P[a+'angle'].translate((0,s*t,0)).distance(wall),6))
print('nominal pilot clearance and limiting angle deg',.14,degrees(2*asin(.14/(2*hypot(43.5,46)))))
