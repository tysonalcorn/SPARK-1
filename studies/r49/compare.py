"""R49 - S45 installed and alternate cross-checks."""
from s45 import *
import numpy as np
import tempfile
from collections import Counter
assert s.read('studies/s45/collar/draft.zip')==l.read('draft.zip')
assert s.read('studies/s45/results/joint.zip')==l.read('mix45/joint.zip')
v=A()
ex=t('results/exchange')
visible={r['body']for r in t('results/L23-visibility')}
assert len(visible)==2011 and {k for k in v if k not in visible}=={'1654-D24_exclusion','1704-S25_dummy'}
assert len(ex)==len(visible) and {r['body']for r in ex}==visible
print('L23 and S45 have the identical 2013-body archive.',len(visible),'visible solids,',len(t('results/L23-visibility')),'S45 regions')
B={k:bounds(q) for k,q in v.items()}
box=np.array([B[k]for k in visible])
print('Visible bounds',box[:,:3].min(axis=0),box[:,3:].max(axis=0),'span',box[:,3:].max(axis=0)-box[:,:3].min(axis=0))
w=set(r['id'] for r in t('results/scope') if r['status']=='retire'and r['option']=='G45')
assert len(w)==140 and w.issubset(v)
pc={ 'G45_'+r['id']:q for r,q in zip(table('studies/g45/results/pod.csv',g),cq.Shape.importBrep(io.BytesIO(g.read('studies/g45/results/pod.brep'))).Solids(),strict=True)}
alt={k:q for k,q in v.items()if k not in w}|pc
assert set(alt)=={r['id']for r in t('results/cross-order')} and len(alt)==1923
b=B|{k:bounds(q)for k,q in pc.items()}
near={(k,j)for k in pc for j in alt if (j not in pc or j>k)and ov(b[k],b[j])}
assert near=={(r['changed'],r['other'])for r in t('results/cross-option')}
print('Alternative S45-L23 with G45 pod',len(alt),len(near),'pair maximum mm3',max(vol(alt[k].intersect(alt[j])) for k,j in near))
for sign in (1,-1):
 cow=v['cowl_'+str(sign)]
 for shift in [0.55,.71]:
  print('Cowl shift, fastener contacts',sign,shift,[round(touch(cow.translate((0,sign*shift,0)),v['cowl_M4x55_%s_%s'%(sign,h)]),6)for h in (259,374)])
 for roll in (.65,-.65):
  p1=cow.rotate((0,0,303),(1,0,303),roll)
  print('Seam collision',sign,roll,'with both sides displaced inward by mm',[(dy,round(touch(p1.translate((0,-2*sign*dy,0)),v['cowl_'+str(-sign)]),5))for dy in (0,.35,.55,.7)])
# Isolated ledge comparisons, 36 independent configurations.
hits=[]
for k in ('994-T8_U2_front_L','995-T8_U2_rear_L','1446-T8_U2_rear_R','1447-T8_U2_front_R'):
 tip=v[k].intersect(cq.Solid.makeBox(410,410,30,(-205,-205,889.00001)))
 for d in (0,1,4,8,16,32,64,120,195):
  q=tip.translate((0,d,0)if k.endswith('_L')else (d if 'front'in k else -d,0,0))
  bb=bounds(q)
  hits.append(sum(vol(q.intersect(p)) for n,p in v.items()if n.startswith('J23_')and ov(bb,b[n])))
print('Isolated ledge samples',len(hits),'max total overlap',max(hits))
with tempfile.TemporaryDirectory()as folder:
 for module in sorted(set(r['module']for r in ex)):
  file=Path(folder)/module
  file.write_bytes(s.read('studies/s45/exchange/'+module))
  group=[r for r in ex if r['module']==module]
  items=cq.importers.importStep(str(file)).solids().vals()
  assert len(items)==len(group)
  error=0
  for i,(q,r) in enumerate(zip(items,group)):
   assert i==int(r['zero_based'])
   error=max(error,max(abs(x-y)for x,y in zip(bounds(q),B[r['body']])))
  print(module,len(items),'max absolute bound delta mm',error)
  assert error<.001

