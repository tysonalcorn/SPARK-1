"""Independent R46 overlay. No physical work. Run from R46 root with CadQuery 2.7."""
from verify import *
import cadquery as cq, math, functools
from itertools import product
def brep(z,n,keys=None):
 f=zipfile.ZipFile(io.BytesIO(z.read(n+'.zip')))
 if keys is None:keys=f.read('order.txt').decode().splitlines()
 shapes=cq.Shape.importBrep(io.BytesIO(f.read('assembly.brep'))).Solids()
 assert len(set(keys))==len(keys)==len(shapes)
 return dict(zip(keys,shapes))
@functools.lru_cache(None)
def box(s):
 a=s.BoundingBox()
 return a.xmin,a.ymin,a.zmin,a.xmax,a.ymax,a.zmax
def collide(a,b):
 u,v=box(a),box(b)
 return all(min(u[i+3],v[i+3])-max(u[i],v[i])>1e-5 for i in range(3))
conflicts=[['view','moving','fixed','volume_mm3','release']]
def test(view,moves,static):
 witnesses=[]
 for i,u in moves.items():
  for j,v in static.items():
   if not collide(u,v):continue
   vol=sum(abs(c.Volume())for c in u.intersect(v).Solids())
   if vol>1e-5:conflicts.append([view,i,j,round(vol,5),0]);witnesses.append(j)
 return witnesses
def ids(t):return [x['id']for x in t]
s=get('S42');g=get('G42');l=get('L20')
material={r['id']:float(r['density_g_cm3'])for r in rows(s.read('studies/s39/results/parts.csv'))if r['density_g_cm3']!='gauge'}
body={};units=Counter();copies=0;unique={}
for pose in ['front','back']:
 t=table('S42',pose)
 p=brep(s,'studies/s42/results/'+pose,ids(t))
 for r in t:
  if r['group']=='bench envelope':continue
  n=r['id'];q=p[n]
  assert max(abs(x-y)for x,y in zip(map(float,r['bounds'].split()),box(q)))<.002
  if n in unique:
   assert unique[n]==r
   copies+=1;continue
  unique[n]=r
  if '_218_' in n or n.endswith('_218') or n.startswith('post'):continue
  body[n]=q if n.endswith('_855')or '_855_'in n else q.translate((0,0,45))
  units[r['group']]+=float(r['mm3'])*material[n]/1e6
assert copies==240 and len(unique)==280 and len(body)==232
a=table('G42','adapter');fixture=brep(g,'studies/g42/results/Envelope',ids(a))
plate=post=0
for r in a:
 n=r['id'];v=fixture[n].Volume()
 assert abs(v-float(r['volume']))<.02
 m=v*(7.85 if n.endswith('_end')else 2.70)/1e6
 if n=='adapter'or n.endswith('_end'):plate+=m
 else:post+=m
assert abs(plate-3.3733583)<1e-6
h={r['id']:r for r in table('L20','all-mass')}
l20=brep(l,'table')
assert set(h)==set(l20)
neck={n:v for n,v in l20.items()if not h[n]['role'].startswith('bench')}
headkg=sum(float(h[n]['g'])for n in neck)/1000
total=70+plate+post+sum(units.values())+headkg
print('Unique S42 article IDs',len(unique),'shared',copies,'retained',len(body),'both cover sets as an accounting scenario only')
print('S39 assigned densities kg',dict(units))
print('G42 plate + screws',round(plate,6),'posts',round(post,6),'remaining S42 structure',round(sum(units.values()),6))
print('L20',len(neck),'records',round(headkg,6),'kg excluding bench. Sum with OEM base before pack',round(total,6))
print('Before integration, corrected G42 reserve after substituting L20 only, N60',round(110-70-plate-16.6-headkg,6))
for state,moving,fixed in [('frame vs adapter',body,fixture),('L20 vs frame',neck,body|fixture)]:
 print(state,len(test(state,moving,fixed)),'positive-volume pairs')
print('Nonbench head Z min/max',min(box(s)[2]for s in neck.values()),max(box(s)[5]for s in neck.values()))
print('Skin union limits',*[round(f(box(body[k])[i]for k,a in unique.items()if a['group']=='panel'),3)for i,f in enumerate([min,min,min,max,max,max])])
ledger=[['pack','base_kg','plate_screws_kg','posts_kg','provisional_S42_kg','L20_kg','pack_kg','partial_kg','rest_to_110_kg','rest_to_125_kg','release']]
for r in table('EE42','mass'):
 if r['base']!='MP400' or r['pack'] not in ('N30','N40','N50','N60'):continue
 mode=r['pack'];kg=float(r['pack_kg'])
 ledger.append([mode]+[round(v,6)for v in [70,plate,post,sum(units.values()),headkg,kg,total+kg,110-total-kg,125-total-kg]]+[0])
 print(mode,'mass + remaining to 110 kg',ledger[-1][-4:-2])
 L,W,H=[float(r['case_'+j])for j in 'lwh']
 for Z in [424,471,520]:
  # EE42 bare dimensions, axis-aligned, no ad hoc rotation of protected packs
  bat=cq.Solid.makeBox(L,W,H,(-L/2,-W/2,Z))
  hits=test(mode+' centered z'+str(Z),{'case':bat},body|fixture)
  print('  z',Z,len(hits),'contacts',Counter(unique[x]['group']if x in unique else x for x in hits))
write('contact.csv',conflicts);write('mass.csv',ledger)
print('No mount or integration credit. Selected center positions only. No extrapolation to arbitrary bays.')

