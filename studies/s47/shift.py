"""Standalone 52 V fit experiment. No external charging, power, fabrication or transfer."""
from base47 import *
D=load((out/'S47.zip').read_bytes())
P=dict(zip([r['id'] for r in read(Path('parts/payload.csv').read_bytes())],cq.importers.importStep('parts/EE48-cassette.step').val().Solids(),strict=True))
for r in read(Path('parts/cart_mass.csv').read_bytes()):
 if r['id'].startswith('D'):D.pop(r['id'])
raw=loadG()
N={};R=[];mass=0
def change(k,t,rho):
 global mass
 q=t.clean()
 assert len(q.Solids())==1 and q.isValid(),k
 for sign,t in [(1,q),(-1,(P|D)[k])]:
  m=t.Volume()*rho*sign/1e6;mass+=m
  R.append([k,sign,m,*t.Center().toTuple(),0])
 N[k]=q
floor=P['floor'];bed=raw['D0bed']
for x in (-47,47):
 k='Dwing'+str(x)
 b=raw[k].fuse(bx(x-12,335,198.5,x+12,346,208))
 bed=bed.fuse(bx(x-12,338,208,x+12,346,211))
 floor=floor.cut(bx(x-12,331,209,x+12,344,216))
 for i,X in enumerate((x-5.5,x+5.5)):
  b=b.cut(post(X,337.5,198,2.35,5.5),slot(X,337.5,202.5,4.12,6,.35*i))
  bed=bed.cut(post(X,337.5,207,4.6,4.5))
  j=k+'_M4x14_'+str(i)
  change(j,D[j].translate((0,6,0)),7.85)
 j=k+'_dog';change(j,D[j].translate((0,6,0)),7.85);change(k,b,2.70)
change('D0bed',bed,2.70);change('floor',floor,2.7)
print('increment',mass,flush=True)
wr('moved-key-mass','id sign kg x y z release',R)
P['floor']=N['floor'];K=P|N
save(out/'EE48-moved-key.zip',K)
D.update(K)
verify(D,K,'moved-seat')
F=dict(zip([q['id']for q in read(Path('parts/receiver.csv').read_bytes())],cq.Shape.importBrep('parts/receiver.brep').Solids(),strict=True))
live={k:t for k,t in D.items() if not k.startswith(('Dtop_','Dlid_','Dfore_cover','Daft_cover','Dbeam_screw','Dface_bar','AMrisers'))}
live.update({'j'+k:t for k,t in F.items() if k not in {'screw','index','lockcheck','crosshead','coupling-121','coupling89'}and not k.startswith('cap')})
B={k:bbox(v)for k,v in live.items()};U=[]
def sample(tag,key,q,travel):
 a=bbox(q);hits=[];nearby=0
 for k,t in live.items():
  if k==key or not near(a,B[k]):continue
  nearby+=1;v=common(q,t)
  if v>.0001:hits.append(k+' @ '+str(round(v,5)))
 U.append([tag,key,travel,nearby,len(hits),' / '.join(hits),0])
for x in (-47,47):
 k='Dwing'+str(x)
 sample('receiver',k,D[k],0)
 for i,X in enumerate((x-5.5,x+5.5)):
  j=k+'_M4x14_'+str(i)
  sample('driver',j,post(X,337.5,84.5,2.55,110).fuse(post(X,337.5,18,14,66.5)),0)
  for h in (0,1,5,10,14,27,48,70):sample('screw',j,D[j].translate((0,0,-h)),h)
  del live[j]
 j=k+'_dog'
 for h in (0,1,2,3,4,6,8,9,10,11):sample('lift',j,D[j].translate((0,0,h)),h)
 for h in (0,1,4,10,18,35,50,100,175):sample('exit',j,D[j].translate((0,h,11)),h)
 del live[j]
 for h in (0,1,1.35,1.36,2,4):
  v=common(floor.translate((0,h,0)),D[j]);U.append(['contact after gate loss',j,h,1,int(v>.0001),v,0])
wr('moved-check','stage key mm near hits witnesses_mm3 release',U)
print(len(U),[r for r in U if r[4]][:10])
