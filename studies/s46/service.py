# SPDX-License-Identifier: MIT
"""Conservative continuous travel of each moving box against installed OCC geometry in S46."""
from assembly import *
D=load((out/'S46-full.zip').read_bytes())
B={k:bbox(v)for k,v in D.items()}
cart={r['id']for r in read(Path('traction/cart.csv').read_bytes()) if r['group']in ('cart','cap')}
bank={'ESX_AM12_5','ESX_HC6','ESX_B5_3','TS35'}
pair={k for k in D if k.startswith(('HC','B5','spine'))}
rear={'T8_U0_rear_L','T8_U0_rear_R'}
cowl={k for k in D if k.startswith(('cowl_','tube_'))}
lower={k for k in D if k.endswith('_259')and k.startswith(('bumper_', 'keeper_', 'heel_'))}
stop={'lock-1','lock1','stop'}
body=set(D)
log=[];res=[];membership=[]
def test(tag,ids,remove,dx,roll=0,dy=0,dz=0,extra=0):
 n=0;bad=[]
 assert not (remove|ids)-body
 for k in sorted(ids):
  q=D[k].rotate((49,0,291),(50,0,291),roll).translate((0,dy,dz)) if roll or dy or dz else D[k]
  m=list(bbox(q));m[0]+=min(dx,0);m[3]+=max(dx,0)
  m[1]-=extra;m[4]+=extra
  v=cq.Solid.makeBox(*[m[j+3]-m[j]for j in range(3)],m[:3])
  for j in sorted(body-ids-remove):
   if not near(m,B[j],-1e-5):continue
   vol=common(v,D[j]);n+=1
   log.append([tag,roll,dy,dz,k,j,round(vol,6)])
   if vol>.0001:bad.append(j)
 res.append([tag,roll,dy,dz,dx,extra,len(ids),len(remove),n,len(bad),' '.join(sorted(set(bad)))])
 print(tag,roll,dy,dz,len(ids),n,len(bad),' '.join(sorted(set(bad)))[:140],flush=True)
for label,ids in dict(cart=cart,bank=bank,pair=pair,rear=rear,cowl=cowl,lower=lower,stop=stop).items():
 membership.extend([[label,id] for id in sorted(ids)])
wr('service-groups','group id',membership)
test('bank first',bank,rear,-350)
test('pair first adverse',pair,rear,-325)
test('pair after bank',pair,rear|bank,-325)
test('pair after bank expanded',pair,rear|bank,-325,extra=1.5)
test('front closed',cart,cowl,500)
test('secondary only',cart,cowl|stop,500)
test('primary only',cart,cowl|lower,500)
for a,y,z in [(0,0,0),(.35,0,0),(-.35,0,0)]+[(r,j,1.25) for r in (-.65,-.35,.35,.65) for j in (-1.1,1.1)]:
 test('upper cart isolated',cart,cowl|lower|stop,500,a,y,z)
wr('service-details','test roll dy dz id other mm3',log)
wr('service','test roll dy dz x_mm y_extra_mm movers removed nearby hit_boxes obstacles',res)
