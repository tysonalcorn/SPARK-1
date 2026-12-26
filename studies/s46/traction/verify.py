# SPDX-License-Identifier: MIT
"""Independent conservative sweep check for rail witnesses plus gate checks."""
from read import *
def rows(k):return list(csv.DictReader(open(k+'.csv')))
D=load(sys.argv[1]);out=[]
for r in rows('sweep'):
 if int(r['hits'])==0:continue
 assert r['variant']=='aft' and r['test'].startswith('withdraw_')
 h=float(r['growth_mm']);a=[float(v)for v in r['bounds'].split()]
 test=cq.Solid.makeBox(*(a[i+3]-a[i]+2*h for i in range(3)),tuple(q-h for q in a[:3]))
 for key in r['IDs'].split():
  rail=D[key];x=sum(abs(s.Volume())for s in test.intersect(rail).Solids())
  out.append([r['test'],key,h,round(x,6),round(test.distance(rail),5)])
write('swept-rail','part rail expansion common_mm3 distance_mm',out)
assert len(out)==22 and max(x[3]for x in out)<.0001
assert len(rows('parts'))==139 and len(rows('interference'))==453
assert [(t['variant'],float(t['common_mm3'])) for t in rows('interference') if float(t['common_mm3'])>.0001]==[('flat_original',336),('edge_original',336)]
assert len(rows('contacts'))==72 and len(rows('energy'))==192
Q=load('side-only-replaces.zip');assert Q['S9_cap1'].isValid()and abs(D['S9_cap1'].Volume()-Q['S9_cap1'].Volume()-1452)<1e-4
for tag in ['aft','edge','flat']:
 T=load(tag+'.zip')
 for k,s in T.items():
  assert s.isValid()
  if k.startswith('cart_'):assert abs(s.Volume()-D[k[5:]].Volume())<.01
  if k.startswith('fixed_riser') or (k.startswith('fixed_runner')and tag=='aft'):
   sides=['L_rail','R_rail']if tag=='aft'else['L_rail']
   assert min(s.distance(D[j]) for j in sides)<1e-5
 names=[r['id']for r in rows('parts')if r['variant']==tag];assert names==list(T)
print('verified',len(D),len(out))
