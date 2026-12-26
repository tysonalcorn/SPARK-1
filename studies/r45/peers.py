"""Independent S41 fit checks. Peer inputs only at the specified hashes."""
from verify import *
from itertools import product
from collections import Counter
import cadquery as cq,numpy as np
cq.Shape._bool_op.__defaults__=(False,)
def shape(b):return cq.Shape.importBrep(io.BytesIO(zread(b).read('assembly.brep'))).Solids()
def bounds(a):
 b=a.BoundingBox()
 return np.array((b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax))
def common(a,b):return sum(abs(s.Volume())for s in a.intersect(b).Solids())
def group(order,blob):
 d=dict(zip(order,shape(blob),strict=True))
 assert len(d)==len(order)
 return d
def save(n,r):
 with open(n+'.csv','w',newline='')as f:csv.writer(f,lineterminator='\n').writerows(r)
def check(tag,a,b):
 ids=list(b)
 q=np.array([bounds(s)for s in b.values()])
 hits={};cand=0
 for k,s in a.items():
  bb=bounds(s)
  sel=np.where(np.min(np.minimum(q[:,3:],bb[3:])-np.maximum(q[:,:3],bb[:3]),axis=1)>1.e-5)[0]
  cand+=len(sel)
  for j in sel:
   v=common(s,b[ids[j]])
   if v>1.e-5:hits[k,ids[j]]=v
 if tag:print(tag,len(a)*len(b),cand,len(hits),len({k[0] for k in hits}),round(sum(hits.values()),5),flush=True)
 return hits
def cyl(x,y,z,Z,d):return cq.Solid.makeCylinder(d/2,Z-z,(x,y,z))
if __name__=='__main__':
 d=Path('inputs/peers')
 u=data('results/tower.zip')
 for a in tr('peer-inputs'):
  assert sha(u if a['source']=='S41' else (d/a['file']).read_bytes())==a['sha256']
 t=group([r['id']for r in tr('tower')],u)
 plate=t.pop('T_interface')
 g=group([r['id']for r in rows((d/'Cradle.csv').read_bytes())],(d/'Cradle.zip').read_bytes())
 h=(d/'integrated.zip').read_bytes()
 l=group(zread(h).read('order.txt').decode().splitlines(),h)
 assert len(g)==96 and len(t)==347 and len(t|g)==443 and len(l)==1033
 ids={v['id'] for v in tr('tower')if v['group']=='bracket'}
 shared={v['id']for v in rows(data('results/parts.csv','s39'))}
 add={k:s for k,s in l.items()if k not in shared}
 print('S41 / G41 / L19 total / new',len(t)+1,len(g),len(l),len(add),flush=True)
 assert len(ids)==140 and len(add)==702
 assert not check('cradle vs torso',g,t)
 assert not check('head extra vs bracket',add,{k:t[k] for k in ids})
 hits=check('head extra vs cradle',add,g)
 truth={}
 for r in tr('peer-cross'):
  if r['stage']=='L19 additional vs G41' and int(r['hits']):
   for pair in r['objects'].split():
    name,v=pair.rsplit('=',1)
    truth[r['id'],name]=float(v)
 print('matches',len(truth),flush=True)
 assert set(hits)==set(truth) and max(abs(truth[k]-v)for k,v in hits.items()) < .00002
 save('cross',[('L19_id','G41_id','common_mm3','release')]+[(a,b,round(v,6),0)for(a,b),v in sorted(hits.items())])
 tables={r['id']:t[r['id']]for r in tr('tower')if r['group']=='table'and r['id']!='T_interface'}|{'T_interface':plate}
 check('extra L19 vs S41 table only',add,tables)
 tools=[['site','gauge','contact','common_mm3','release']]
 window=shape(data('results/alternate-port.zip'))[0]
 for i,j in product((-1,1),repeat=2):
  suffix=f'{i}_{j}'
  for label,v in [('short Ø28',cyl(i*130,j*130,190,350,28)),('tall Ø28',cyl(i*130,j*130,190,450,28)),('under Ø28',cyl(i*130,j*130,50,162.6,28))]:
   blocked=check('',{suffix:v},{k:s for k,s in (t|g).items()if not k.startswith('T_'+suffix+'_')})
   tools.append([suffix,label,' '.join(q[1]for q in blocked),round(sum(blocked.values()),7),0])
  for label,v in [('bit',cyl(i*62,j*125,115,177,6)),('head',cyl(i*62,j*125,70,182,8.5)),('shank',cyl(i*62,j*125,75,222,5))]:
   for name,host in [('S41',plate),('S41_P',window),('G41',g['T_interface'])]:
    q={k:s for k,s in (t|g|{'T_interface':host}).items()if k!='floor_M5_'+suffix}
    if name!='G41':q={k:s for k,s in q.items()if k in t or k=='T_interface'}
    blocked=check('',{suffix:v},q)
    tools.append([suffix,name+' '+label,' '.join(q[1]for q in blocked),round(sum(blocked.values()),7),0])
 save('access',tools)
 print('blocked',Counter(r[1]for r in tools[1:]if r[2]))
 mounted={k:s for k,s in g.items()if k!='T_interface'}
 clash=check('S41 port host vs G41',{'plate':window},mounted)
 print('host collisions',Counter('shoe'if n.startswith('shear')else 'fastener' for k,n in clash))
 save('host',[['G41_id','S41_P_mm3','release']]+[[n,round(v,7),0]for (_,n),v in sorted(clash.items())])
