"""Digital R55. Run from report with CadQuery 2.7. Millimetres and kilograms."""
from pathlib import Path
import csv,zipfile,io,sys,hashlib
import cadquery as cq
from reference import resolve
cq.Shape._bool_op.__defaults__=(False,)
G=Path('../G51/studies/g51/results');L=Path('../L29')
def rows(f):return list(csv.DictReader(f.open()))
def ids(f):return [a['id']for a in rows(f)]
def read(f,b):return dict(zip(ids(f),cq.Shape.importBrep(str(b)).Solids(),strict=True))
def cad(z):
 with zipfile.ZipFile(z)as f:
  return dict(zip(f.read('order.txt').decode().splitlines(),cq.Shape.importBrep(io.BytesIO(f.read('assembly.brep'))).Solids(),strict=True))
def bb(a):
 b=a.BoundingBox();return b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax
def valid(a,b):
 return max(abs(i-j)for i,j in zip(bb(a),bb(b)))<.0001 and abs(a.Volume()-b.Volume())<max(.001,a.Volume()*1e-8)
def common(a,b):return sum(abs(i.Volume())for i in a.intersect(b).Solids())
def near(a,b):return min(min(a[i+3],b[i+3])-max(a[i],b[i])for i in range(3))>1e-5
def cyl(x,y,z,r,h):return cq.Solid.makeCylinder(r,h,(x,y,z))
def hostAndYaw():
 original=(L/'robot.zip').exists()
 if original:
  host=read(L/'G50-alternate.csv',L/'G50-alternate.brep')
  U=cad(L/'unit.zip')
 else:
  root=Path(sys.argv[1])/'studies/r54'
  def get(p,table):
   out={};files={}
   for t in rows(p/table):
    if not t['file']:continue
    k=t['file']
    if k not in files:files[k]=cq.Shape.importBrep(str(p/k)).Solids()
    out[t['id']]=files[k][int(t['solid_index'])]
   return out
  nat=get(root/'native','order.csv');patch=root/'derived/drive'
  host=nat.copy()
  changes=get(patch,'delta.csv')
  for r in rows(patch/'delta.csv'):
   orig=r['native_id'];new=r['id'];act=r['action']
   if orig:del host[orig]
   if act=='rename':host[new]=nat[orig]
   elif act!='remove':host[new]=changes[new]
  U=read(L/'parts.csv',L/'unit.brep')
 return host,U
def load():
 original=(L/'robot.zip').exists()
 host,U=hostAndYaw()
 X=read(G/'axles.csv',G/'axles.brep')
 replacements={r['id']for r in rows(L/'increment.csv')if r['action']=='remove'}
 gone=set(ids(G/'remove.csv'));retained=set(ids(resolve(L/'fixed-weight.csv')))-replacements
 assert len(host)==2335 and len(X)==58 and len(replacements)==30 and len(gone)==58 and len(U)==79 and len(retained)==18
 assert (gone|replacements|retained)<=host.keys()
 V={k:v for k,v in host.items()if k not in gone|replacements}|X|U
 assert len(V)==2384
 if original:
  base=cad(L/'S49F.zip');full=cad(L/'robot.zip')
  bare=read(G/'bare.csv',G/'bare.brep');fixed=read(G/'fixed.csv',G/'fixed.brep')
  assert set(bare)==host.keys()-gone-retained-replacements and set(fixed)==retained|replacements
  assert len(full)==2257 and full.keys()==(base.keys()-replacements)|U.keys()
  for x,y in ((bare,host),(fixed,host),(U,full)):
   errors=[k for k,q in x.items()if not valid(q,y[k])]
   print('archived matched bounds and volumes',len(x)-len(errors),'of',len(x),'different',errors[:12])
   assert not errors
  panels=[r['id']for r in rows(L/'installed.csv')if r.get('panel')=='1']
  print('original panel positions',len(panels))
  print('absent/changed L29', [k for k in panels if k not in full or not valid(base[k],full[k])])
  print('absent/changed G51 composite', [k for k in panels if k not in V or not valid(base[k],V[k])])
 return V,U
def test(V,U):
 B={k:bb(v)for k,v in V.items()}
 def collision(q,keys):
  a=bb(q);h={}
  for k in sorted(keys):
   if near(a,B[k]):
    z=common(q,V[k])
    if z>.0001:h[k]=round(z,5)
  return h
 def mm(boxes):return [round(max(a[i+3]for a in boxes)-min(a[i]for a in boxes),4)for i in (1,0,2)]
 print('composite occurrences and parked width length height',len(V),mm([q for k,q in B.items()if k not in ('S25_dummy','D24_exclusion')]))
 assert all(x.isValid()for x in U.values())
 mesh={k:x for k,x in V.items()if k not in U}
 count=0;contacts=[]
 for k,q in U.items():
  count+=sum(near(B[k],B[j]) for j in mesh)
  for u,r in collision(q,mesh).items():contacts.append((k,u,r))
  mesh[k]=q
 print('new centered insertions including peer candidates, hits',count,contacts[:15])
 tab={r['id']:r for r in rows(L/'parts.csv')}
 rotor=sum(float(r['g'])for r in tab.values()if r['spin']=='1')
 errs=[k for k,r in tab.items()if r['basis']in ['Al','7075','PUR','steel'] and abs(float(r['g'])-U[k].Volume()*dict(Al=.0027,PUR=.00119,steel=.00785,**{'7075':.00281})[r['basis']])>1e-6]
 assert not errs
 print('catalog g, kit kg, rotating kit g without motor internals',tab['AHM']['g'],round(sum(float(r['g'])for r in tab.values())/1000,6),round(rotor,4))
 for angle in [-60.10,-60.01,-60,-59.99,-25,0,25,59.99,60,60.01,60.10]:
  q=U['rail'].rotate((0,0,0),(0,0,1),angle)
  print('stop',angle,[(round(q.distance(V[k]),5),round(common(q,V[k]),6))for k in ['anvil_0','anvil_1']])
 for sign in [1,-1]:
  for x in [.69,.7,.71]:
   q=U['rail'].translate((0,0,x*sign))
   print('axial impact',sign*x,collision(q,[k for k in U if k.startswith('cushion')]))
 for deg in [0,.10,.20,.22,.23,.24,.25]:
  h=U['bridge'].rotate((0,0,0),(0,0,1),deg)
  q=U['stator_M25_0']
  print('single M2.5 centered vs bridge clock angle/gap/overlap',deg,round(h.distance(q),6),round(common(q,h),6))
 for s in [-1,1]:
  for extra in [60,62,65,67,70,75]:
   q=cq.Solid.makeBox(15.8,31.5+extra,15.70,(-7.9,66 if s==1 else -97.5-extra,1016.15))
   print('side plug',s,extra,collision(q,V))
 for r in [40,40.5,41,41.5]:
  q=cyl(0,0,868.7,r,211.3)
  print('drop radius',r,collision(q,['fixed_base']+[n for n in U if n.startswith('tube')]))
 for k in ['stator_M25_0','post_M6_0','output_M3_0','cap_M4_0','end_M5_0_0','tiefoot_0_0','topflat_0']:
  a,b,c,d,e,f=B[k];x=(a+d)/2;y=(b+e)/2
  r=2.1 if k.startswith('stator')else 2.55 if k.startswith('output')else 4 if k.startswith(('post','end'))else 3.1
  tool=cyl(x,y,f,r,99).fuse(cyl(x,y,f+99,12,91)) if not k.startswith('tiefoot')else cyl(x,y,c-80,3.7,80).fuse(cyl(x,y,c-170,12,90))
  stage=int(tab[k]['stage'])if k in tab else 10 if k.startswith('tiefoot')else 12
  early=set(i for i,t in tab.items()if int(t['stage'])<=stage)
  if stage>=3:early.add('fixed_base')
  if stage>=10:early.update(i for i in V if i.startswith('tiefoot'))
  if stage>=12:early.update(i for i in V if i.startswith(('U24_neck','mount_M4','topflat')) or i=='roof')
  e1=collision(tool,early-{k});late=collision(tool,set(V)-{k})
  print('selected tool',k,'bare',len(e1),'closed',len(late),'first',sorted(late)[:2])
if __name__=='__main__':test(*load())
