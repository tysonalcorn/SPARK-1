"""R57 alternative accounting and ideal stop comparison, run inside report."""
from pathlib import Path
from math import fsum, hypot
from itertools import product
import sys,csv
g=Path(sys.argv[1]) if len(sys.argv)>1 else Path('../G54/studies/g54')
s=Path(sys.argv[2]) if len(sys.argv)>2 else Path('../S52/studies/s52')
e=Path('../EE54/hardware/electrical/ee54/tables')
def rows(p,k):
 with (p/(k+'.csv')).open()as f:return list(csv.DictReader(f))
def one(a,**kw):
 x,=[r for r in a if all(r[k]==str(v)for k,v in kw.items())]
 return x
def near(a,b):assert abs(float(a)-float(b))<2e-5,(a,b)
def qty(t,*fields):return tuple(float(t[k]) for k in fields)
def printv(k,*v):print(k,*[round(y,6)if isinstance(y,float)else y for y in v])
def res(k):return rows(g/'results',k)
def out(k):return rows(s/'out',k)
def comm(k):return rows(s/'commercial',k)
R=fsum(float(t['signed_kg'])for t in res('retirement'))
m,z=qty(one(rows(e,'mass'),study='G52',case='park_test',unit='5.0'),'kg','z')
dh,dz=qty(one(out('mass_delta'),change='change head once'),'kg','dz_kgmm')
M=m+dh-10-R
J=m*z+dz-10*67.5-R*208
printv('pre-adapter upper kg and optimistic Z',M,J/M)
for base,deck,cargo,own in [('Apollo',270,80,40),('Poseidon',320,150,80)]:
 for drop in (0,6):
  t=one(res('alternatives'),base=base,load='park_test',receiver=2,keep_D=int(not drop))
  m=M+2-drop
  j=J+2*deck-drop*290.5
  near(t['gross'],m+own);near(t['upperZoptimistic'],j/m)
  hits=[r['feature']for r in res('platform_fit')if r['name']==base and float(r['x'])==0 and float(r['mm3'])>0]
  printv(base,'D removed kg',drop,'spare, gross kg and upper Z mm',cargo-m,m+own,j/m,'centered overlap excluding old controllers and omitted pack',[k for k in hits if k not in ('J1','J2')and not (drop and k=='D')])
  if base=='Apollo':
   z=(j+100*own)/(m+own)
   near(t['combinedZoptimistic'],z)
   printv('Apollo combined Z mm, excess kg m, required upper drop mm, equivalent removal at Z1000 kg',z,(z-300)*(m+own)*.001,(z-300)*(m+own)/m,(z-300)*(m+own)/700)
c=one(comm('mass'),posture='park_test',illustration_extra_kg=0)
hub=float(c['starting_kg'])-float(c['delete_kg'])+2*4.5+float(c['sinks_kg'])
near(hub,c['resulting_kg'])
printv('assist subtotal S51 old support basis kg, support-only adjustment estimate',hub,hub-.392548824)
printv('two hubs rated-stall thermal W from motor constant and shaft W at 60mm/s for 9 Nm',2*(9/1.30)**2,2*9*.060/.070)
for mu in (.6,.8):
 printv('equal friction assist paired scores 9 and 24 Nm /108',mu,*[one(comm('route_score'),extra_kg=0,mu=mu,hub_Nm=h)['all_three']for h in (9,24)])
q=out('Q_mass')
for i in q:
 j=one(res('mass'),tag='Q54',pose=i['pose'],unit=i['per_drive'],extra=i['extra'])
 for k in ('kg','x','y','z'):near(j[k],i[k])
print('G54 and S52-Q cross-checked',len(q))
sides=rows(g/'results','stop_summary')
# A free-rolling fault retains all normal loads, no brake on affected contacts.
# Zero yaw on the two tracks fixes force demand per side. No redistribution across sides.
for label,failed in [('openLF',(0,)),('openRF',(1,)),('diag1Off',(0,3)),('diag2Off',(1,2)),('leftOff',(0,2))]:
 for mu in [.6,.35]:
  limits=[]
  for (pose,u,growth),(dx,dy),tw in product([('park_test',5.,0),('margin',6.,2)],[(0,0),*product([-24,24],repeat=2)],[-.05,0,.05]):
   i=one(q,pose=pose,per_drive=u,extra=growth)
   m,x,y,z=qty(i,'kg','x','y','z')
   l=(1+(y+dy)/236)/2
   def balance(a):
    f=(202+x+dx+a*z)/378
    b=[f*l+tw,f*(1-l)-tw,(1-f)*l-tw,(1-f)*(1-l)+tw]
    return min(b)*m*9.80665>5 and all(a*d<=mu/1.5*sum(b[j]for j in (k,k+2)if j not in failed)for k,d in enumerate([l,1-l]))
   low,hi=0,.5
   for _ in range(45):
    mid=(low+hi)/2
    if balance(mid):low=mid
    else:hi=mid
   limits.append(low)
  vals=[]
  for a in (.07,.1):
   n=sum(z>=a for z in limits)
   r=one(sides,n=4,g=a,L=mu,R=mu,case=label)
   near(r['ideal_balance'],n)
   vals.append(n)
  printv(label,mu,'worst ideal g, counts at .07/.1 g per 30',min(limits),*vals)

