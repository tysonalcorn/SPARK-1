"""R52 interface review of frozen alternatives. Read-only, no vehicle or controller access."""
from host import *
import numpy as np
g=Path('../G48/studies/g48/results')
u=Path('../EE49/hardware/electrical/ee49')
def rows(x):return list(csv.DictReader(x.open()))
def vehicle():
 b=c.Shape.importBrep(str(g/'vehicle.brep')).Solids()
 return {r['id']:s for r,s in zip(rows(g/'vehicle.csv'),b,strict=True)}
def pack(k):
 z=c.importers.importStep(str(u/(k+'.step'))).val().Solids()
 r=rows(u/'tables'/(k+'.csv'))
 assert len(z)==len(r)
 for a,b in zip(r,z):
  assert np.allclose(list(map(float,a['aabb'].split())),bb(b),atol=.0001),a
  assert b.isValid()
 return {a['id']:s for a,s in zip(r,z)}
def track(T,tag):
 # Compute direct support values on rotated BREP geometry. The bounding boxes are only for pruning.
 B={n:bb(v) for n,v in T.items()if n not in ('S25_dummy','D24_exclusion')}
 def support(t,side):
  si,co=math.sin(math.radians(t))*side,math.cos(math.radians(t))*side
  best=-math.inf;name=''
  for hi,n in sorted(((max(si*a[0],si*a[3])+max(co*a[1],co*a[4]),n)for n,a in B.items()),reverse=True):
   if hi<best-1e-4:break
   ob=T[n].rotate((0,0,0),(0,0,1),t).BoundingBox()
   b=ob.ymax if side==1 else -ob.ymin
   if b>best:best,name=b,n
  return best,name
 s=[-5,-2,0,2,5]
 R,L=[[support(t,d) for t in s]for d in [-1,1]]
 print('Door',tag,'angle / right-left demand from datum',[(t,round(r[0],3),r[1],round(l[0],3),l[1])for t,r,l in zip(s,R,L)])
 a,b=max(R)[0],max(L)[0]
 print('Bias / side residual after 25 mm / zero-bias residual / conservative continuous over +/-5',round((a-b)/2,3),round((812.8-a-b)/2-25,3),round(406.4-max(a,b)-25,3),round(406.4-(a+b)/2-max(a,b)*(1/math.cos(math.radians(1.5))-1)-25,3))
 # Repeat around the intended drive axle midpoint, 13 mm behind the body datum.
 right=max(r[0]-13*math.sin(math.radians(t))for r,t in zip(R,s))
 left=max(l[0]+13*math.sin(math.radians(t))for l,t in zip(L,s))
 res=406.4-(right+left)/2-25
 print('Axle center bias, sample residual, no bias residual, conservative continuous residual at fixed bias',*[round(t,4) for t in ((right-left)/2,res,381.4-max(right,left),res-max(right,left)*(1/math.cos(math.radians(1.5))-1))])
 # For each point, its lateral location is a sinusoid. Over <=3-degree intervals the positive interior maximum is bounded by the larger endpoint times sec(1.5 deg).
def main():
 G=vehicle();N=cad('S47-narrow');R=cad('S47-recovery')
 print('G48, S47 narrow, recovery counts',len(G),len(N),len(R))
 set0=lambda x: set(r['changed']for r in read('bridge-trial') if r['other']=='D24_exclusion'and float(r['mm3'])>.00001 and r['changed'] in x)
 lab=set0(R);V=R['D24_exclusion']
 hits={k:vol(V,R[k])for k in lab}
 print('D24 exclusion bbox/bay hits/volumes',bb(V),len(hits),round(sum(hits.values()),3),'drive overlaps',sorted((k,round(y/R[k].Volume(),5))for k,y in hits.items()if k.startswith('iGVD')))
 print('G48 new retention has these pairs with D24',section(G['D24_exclusion'],{n:G[n]for n in G if 'backup' in n or 'keeper' in n}))
 key={r['id']:s for r,s in zip(rows(g/'keeper_keys.csv'),c.Shape.importBrep(str(g/'keeper_keys.brep')).Solids(),strict=True)}
 print('Cross-check G48 keys against alternative S47 low electronics, not simultaneous', {k:d for k,b in key.items() if (d:=section(b,{n:R[n]for n in lab}))})
 print('G48 driver keys intersecting D24 when installed',section(G['D24_exclusion'],key))
 assert len(lab)==22 and min(hits.values())>0
 W={k:v for k,v in N.items() if k.startswith('W9_') and k not in G}
 prs=rows(g/'skin_pairs.csv')
 assert len(prs)==176 and all(r['key']in G and r['other']in N for r in prs)
 hits=[(r['other'],r['key'],vol(G[r['key']],N[r['other']]))for r in prs]
 assert {x for x,y,z in hits if z>1e-5}==set(W)
 print('Retired S47 trim, studied pairs, nonzero overlaps, trim affected, largest',len(W),len(prs),sum(z>1e-5 for x,y,z in hits),len({x for x,y,z in hits if z>1e-5}),max(hits,key=lambda t:t[2]))
 track(N,'S47');track(G,'G48')
 A=pack('D49');U=pack('U49')
 retired={f'{s}_strap{i}{j}' for s in 'UD' for i in range(2)for j in range(2)}|{f'{s}_upperpad{i}' for s in 'UD'for i in range(2)}|set('D_B30 U_B30 D_tail D_SB50 D_XT60 D_sled'.split())
 H={n:s for n,s in G.items() if n not in retired}
 assert retired.issubset(G) and not set(A|U).intersection(H)
 add=A|U;obs={}
 for n,b in add.items():
  d=section(b,H)
  if d:obs[n]=d
 print('Combined G48 EE49 after D U removal and replacement',len(H),len(A),len(U),len(H|add),'new conflicts vs retained host',obs)
 ctrl={k+str(x)+suffix for x in range(4)for k,suffix in [('cold',''),('iGVD',''),('J','1'),('J','-1')]}
 V=H|add
 print('Controller gauges 16 vs all retained and new neighbors', {k:q for k in sorted(ctrl) if(q:=section(V[k],V,[k]))})
 for n,v in [('pack_in_foam',A),('U_foam',U)]:
  B=v[n];col={k:z for k,z in (H|add).items()if k!=n}
  print('Foam shim limits (other fixed) ',n)
  for j in range(3):
   for sh in [-.1,.1]:
    d=section(B.translate(tuple(sh if i==j else 0 for i in range(3))),col)
    print('axis signed offset mm',j,sh,'hits',len(d),max(d.items(),key=lambda kv:kv[1],default='clear'))
if __name__=='__main__':main()
