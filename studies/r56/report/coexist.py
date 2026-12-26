"""Nominal comparison only. Prefix EE52 and bus additions to keep unique study identifiers."""
from service import *
import zipfile,io
r=Path(sys.argv[2])/'studies/r55'
e=r/'EE52/hardware/electrical/ee52';l=Path('../L30')
def parts(k):
 if (l/(k+'.zip')).is_file():
  with zipfile.ZipFile(l/(k+'.zip'))as z:return dict(zip(z.read('order.txt').decode().splitlines(),cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids(),strict=True))
 return read(l/(k+'.brep'),(l/(k+'.txt')).read_text().splitlines())
def insert(v,u):
 assert not u.keys()&v.keys()
 n=0;hit=[];B={k:box(q)for k,q in v.items()}
 for k,q in u.items():
  a=box(q)
  for h,t in B.items():
   if all(min(a[i+3],t[i+3])-max(a[i],t[i])>1.e-5 for i in range(3)):
    n+=1;c=conflict(q,v[h])
    if c>.00001:hit.append((k,h,round(c,5)))
  v[k]=q;B[k]=a
 print('count, new, checks, hits',len(v),len(u),n,sorted(hit)[:10])
def run():
 if (g/'vehicle.brep').is_file():v=read(g/'vehicle.brep',ids(g/'vehicle.csv'))
 else:
  from contextlib import redirect_stdout
  with redirect_stdout(io.StringIO()):v=load()
 for k in ids(r/'L29/parts.csv')+['fixed_base','T8_U2_front_R','T8_U2_rear_R']:del v[k]
 u={k:q for m in ['unit30','panels','hanger']for k,q in parts(m).items()}
 assert len(u)==92 and all(q.isValid()for q in u.values())
 insert(v,u)
 assert len(v)==2390
 d={k:q for n in ['modules','relief']for k,q in zip(ids(e/'tables'/(n+'.csv')),cq.importers.importStep(str(e/(n+'.step'))).val().Solids(),strict=True)}
 c=rows(r/'S50/studies/s50/out/E52-overlay.csv')
 for t in c:
  if t['action']=='retire':del v[t['id']]
 insert(v,{t['id']:d[t['id']]for t in c if t['action']=='insert'})
 assert len(v)==2377
 if (l/'S50-interface.zip').exists():
  a=parts('S50-interface')
  same=v.keys()&a.keys()
  different=[k for k in same if not valid(v[k],a[k])]
  print('archive common counts, changed, old-only, new-only',len(same),sorted(different)[:8],len(a)-len(same),len(v)-len(same))
 t=(l/'bus36.txt').read_text().splitlines()
 gauges=dict(zip(t,cq.importers.importStep(str(l/'bus36.step')).val().Solids(),strict=True))
 insert(v,{'bus_'+k:q for k,q in gauges.items()})
 assert len(v)==2380
 b={k:box(q)for k,q in v.items()}
 print('width length height mm',*[round(max(x[i+3]for x in b.values())-min(x[i]for x in b.values()),4)for i in (1,0,2)])
 for k,q in gauges.items():
  t=box(q);print(k,tuple(round(c,3)for c in t))
  for axis in [(1,0,0),(0,1,0),(0,0,1)]:
   for travel in [-5,5]:
    w=q.translate(tuple(travel*i for i in axis));a=box(w);hits=[]
    for h,j in b.items():
     if h.startswith('bus_')or any(min(a[i+3],j[i+3])-max(a[i],j[i])<.00001 for i in range(3)):continue
     n=conflict(w,v[h])
     if n>.00001:hits.append((h,round(n,5)))
    if hits:print('5 mm allowance witness',k,axis,travel,sorted(hits)[:3])
if __name__=='__main__':run()
