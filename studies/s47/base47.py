# SPDX-License-Identifier: MIT
"""G47 metal saddles, L25 inspection leaves, S47 secondary catches. Digital only."""
from common import *
def loadG(src='parts'):
 p=Path(src)
 D=dict(zip([r['id']for r in read((p/'body.csv').read_bytes())],cq.Shape.importBrep(str(p/'body.brep')).Solids(),strict=True))
 assert len(D)==2138
 return D
def get(k):return load(Path('parts/'+k+'.zip').read_bytes())
def flipped(s,t):return t if s==1 else t.mirror('XZ')
def bx(a,b,c,d,e,f):return cq.Solid.makeBox(d-a,e-b,f-c,(a,b,c))
def post(x,y,z,r,h):return cq.Solid.makeCylinder(r,h,(x,y,z))
def slot(x,y,z,r,h,dx=0.):
 if not dx:return post(x,y,z,r,h)
 return cq.Workplane('XY',origin=(x,y,z)).slot2D(2*r+2*dx,2*r).extrude(h).val()
def joins(D):
 ret={};m=[]
 def put(k,t,material):
  assert t.isValid()and len(t.Solids())==1,k
  ret[k]=t
  for sign,q in ([(1,t),(-1,D[k])]if k in D else [(1,t)]):
   c=q.Center()
   m.append([k,sign,material,q.Volume()*1e-6*sign*(7.85 if material=='steel' else 2.70),*c.toTuple(),0])
 for s,p in [(1,'D'),(-1,'U')]:
  flip=lambda t:flipped(s,t)
  bed=flip(D[p+'0bed'])
  for x in [-47,47]:
   a=p+'wing'+str(x)
   y=331.50
   b=flip(D[a]).fuse(bx(x-12,335,198.5,x+12,340,208)).clean()
   bed=bed.fuse(bx(x-12,338,208,x+12,340,211)).clean()
   key=cq.Workplane(obj=bx(x-11,326.35,211,x+11,337.1,219)).edges('|Z').fillet(1.5).val()
   for i,X in enumerate((x-5.5,x+5.5)):
    # 4.0 mm metal land below the pocket. M4 through bore into steel spigot. Thread modeled at nominal OD.
    b=b.cut(post(X,y,198,2.35,5.5),slot(X,y,202.5,4.12,6,.35*i))
    bed=bed.cut(post(X,y,207,4.6,4.5))
    key=key.fuse(post(X,y,203,4,8)).cut(post(X,y,202.5,2,12.5),cq.Solid.makeCone(1.65,0,1,(X,y,215)))
    bolt=post(X,y,198.5,2,14).fuse(post(X,y,194.5,3.5,4)).cut(cq.Workplane('XY',origin=(X,y,194)).polygon(6,3/math.cos(math.pi/6)).extrude(2.5).val())
    put(a+'_M4x14_'+str(i),flip(bolt),'steel')
   put(a,flip(b),'aluminium')
   put(a+'_dog',flip(key.clean()),'steel')
  put(p+'0bed',flip(bed),'aluminium')
 wr('key-delta','id sign material kg x y z release',m)
 print('added',sum(i[3]for i in m),'kg',flush=True)
 return ret
def install(D):
 J=get('stationary')
 old=[r['id']for r in read(Path('parts/head.csv').read_bytes())if r['action']=='remove']
 assert len(old)==36 and len(J)==48
 for k in old:del D[k]
 D.update(J)
 return D
if __name__=='__main__':
 D=install(loadG())
 N=joins(D)
 D.update(N)
 save(Path('parts/keys.zip'),N)
 save(out/'station.zip',D)
 print(len(D),flush=True)
 assert not verify(D,N,'key-fit')

