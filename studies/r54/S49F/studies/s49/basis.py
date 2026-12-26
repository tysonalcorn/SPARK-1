# SPDX-License-Identifier: MIT
"""S48 geometry projection. Millimetres, engineering review only."""
from common import *
from collections import defaultdict, Counter
p=Path('in');g=p/'g';e=p/'ee'
def csvin(k):return read(Path(k).read_bytes())
def brep(k):
 ids=[r['id'] for r in csvin(g/(k+'.csv'))]
 d=dict(zip(ids,cq.Shape.importBrep(str(g/(k+'.brep'))).Solids(),strict=True)); assert len(d)==len(ids)
 return d
def take(k):return load((out/(k+'.zip')).read_bytes())
def store48(k,d):save(out/(k+'.zip'),d)
def put(a,b,c,d,h,l):return cq.Solid.makeBox(d-a,h-b,l-c,(a,b,c))
def post(x,y,z,r,h):return cq.Solid.makeCylinder(r,h,(x,y,z))
def rod(x,y,z,r,h):return cq.Solid.makeCylinder(r,h,(x,y,z),(0,1,0))
def match(s,q):return q if s==1 else q.mirror('XZ')
def turn(t,v):return t.rotate((-12.6,0,930),(-12.6,1,930),v)
def prep():
 A=brep('vehicle');B=brep('pilot');N=brep('index_option')
 assert len(A)==2138 and len(B)==6
 A.update(B)
 # G48 housing collides by id with neck housing
 for k in ['housing','output_face']:N['S48_'+k]=N.pop(k)
 assert len(N)==115 and 'housing' in A and 'S48_housing' not in A
 rot={k:turn(t,-1) if k!='S48_housing' else t for k,t in N.items()}
 A.pop('G46_HJ2_90')
 assert len(set(A)&set(rot))==113
 A.update(rot)
 H=load((p/'head.zip').read_bytes())
 for r in csvin(p/'head.csv'):
  if r['action']=='remove':del A[r['id']]
 assert not set(H)&set(A);A.update(H)
 assert len(A)==2151
 E={};audit=[]
 for tag in ('D49','U49'):
  ss=cq.importers.importStep(str(e/(tag+'.step'))).val().Solids()
  for t,r in zip(ss,csvin(e/(tag+'.csv')),strict=True):
   k=r['id'];delta=max(abs(i-j)for i,j in zip(bbox(t),map(float,r['aabb'].split())))
   V=abs(t.Volume()/float(r.get('vol',r.get('volume')))-1)
   audit.append([k,tag,delta,V,t.isValid()])
   assert delta<.01 and V<.001 and t.isValid(),audit[-1]
   E[k]=t
 E['retaining_fork']=cq.importers.importStep(str(e/'forkB.step')).val().Solids()[0]
 for k in ['D_B30','D_tail','D_XT60','D_SB50','U_B30']:del A[k]
 A.update(E)
 wr('import','part file err_mm rel_volume valid',audit)
 wr('sub','group id',[[j,k]for j,m in [('pilot',B),('arm',rot),('head',H),('ee',E)] for k in m])
 print('S48',len(A),flush=True)
 store48('basis',A);store48('small',{k:t for k,t in A.items() if bbox(t)[2]<500})
 for k in ['rib-00','service_plinth','support62','G46_channel','housing','S48_housing']:
  print(k,round(A[k].Volume(),3),len(A[k].Faces()),bbox(A[k]),flush=True)
 verify(A,E,'installed-ee')
 verify(A,rot,'parked')
 verify(A,B,'installed-pilot')
if __name__=='__main__':prep()

