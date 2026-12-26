"""R49, direct parked BREP pair replay for S45. Offline only. Linux Python 3.12."""
from cad import *
from collections import defaultdict,Counter
from multiprocessing import get_context
s=source('SPARK-1-S45-review.zip','1001bca6d9ec6d71f0aad27d09a0d36cc2be63f5812d411d5cbbf3d59cc34851')
assert s.read('studies/s45/collar/draft.zip')==l.read('draft.zip')
v=A()
def data(n):return table('studies/s45/results/'+n+'.csv',s)
skip=defaultdict(set)
for i in data('sequence-omissions'):skip[i['moving']].add(i['absent'])
assert all(set(v)>=x for x in skip.values())
print('Explicit skips by moving ID',[(k,len(r))for k,r in sorted(skip.items())],flush=True)
B={k:bounds(p)for k,p in v.items()}
def delta(k,d):
 if k.startswith('J23_shell'):
  x,y,_=v[k.replace('shell','boss')].Center().toTuple()
  return (x*d/math.hypot(x,y),y*d/math.hypot(x,y),0)
 if 'G28_R_web'in k:return (0,-d,0)
 if k.endswith('_L'):return (0,d,0)
 return (d if 'front'in k else -d,0,0)
def mask(k,d):
 b=B[k]
 off=delta(k,d)
 return {n for n,c in B.items()if n!=k and n not in skip[k] and all(b[i]+off[i]+1e-6<c[i+3] and b[i+3]+off[i]-1e-6>c[i]for i in range(3))}
tasks=[]
for stage,key,pos,who in [('sequence-detail','moving','shift_mm','other'),('web-entry','part','withdrawal_mm','other'),('order-detail','moving','travel_mm','other')]:
 groups=defaultdict(dict)
 for r in data(stage):
  tag=r.get('stage','web')
  if tag=='ledge vs neck':continue # its 36 rows are restricted to a ledge crop
  groups[(tag,r[key],float(r[pos]))][r[who]]=float(r['mm3'])
 for (tag,k,d),others in groups.items():
  if stage=='sequence-detail':
   assert mask(k,d)==set(others),(k,d,mask(k,d)^set(others))
  tasks.append((stage,tag,k,d,others))
for r in data('sequence'):
 assert len(mask(r['moving'],float(r['shift_mm'])))==int(r['close'])
print('Reconciled all early AABB pairs',sum(len(i[-1])for i in tasks if i[0]=='sequence-detail'),flush=True)
def test(task):
 stage,tag,k,d,others=task
 q=v[k].translate(delta(k,d))
 bad={}
 for other,ref in others.items():
  overlap=vol(q.intersect(v[other]))
  if overlap>1.e-4:bad[other]=round(overlap,6)
  assert (overlap>1e-4)==(ref>1e-4),(stage,tag,k,d,other,ref,overlap)
 return stage,tag,k,d,len(others),len(bad),str(bad)
if __name__=='__main__':
 with get_context('fork').Pool(5) as pool:
  findings=[]
  for row in pool.imap_unordered(test,sorted(tasks,key=lambda t:-len(t[-1]))):
   findings.append(row)
   if len(findings)%25==0:print('checked',len(findings),'poses including',sum(r[4]for r in findings),'pairs',flush=True)
 findings=sorted(findings)
 save('sequence-replay.csv','group stage moving shift pairs hits objects',findings)
 for tag in sorted({r[1]for r in findings}):
  cases=[r for r in findings if r[1]==tag]
  print(tag,len(cases),'nonempty poses,',sum(r[4]for r in cases),'CAD pairs,',sum(r[5]>0 for r in cases),'poses blocked')
 print('All included hits agree. Late ledge-only isolated crops excluded.')

