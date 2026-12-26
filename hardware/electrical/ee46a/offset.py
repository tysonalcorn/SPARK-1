"""Check the new offset roller geometry independently from the first G46 snapshot."""
from pathlib import Path
import csv,sys,math,itertools,zipfile
o=Path(sys.argv[1]);C=Path(__file__).resolve().parent/'snapshot'
def read(p,k):return list(csv.DictReader((p/(k+'.csv')).open()))
def bounds(p):return {r['id']:[float(q)for q in r['bounds'].split()]for r in p}
def write(k,a):
 with (o/(k+'.csv')).open('w',newline='') as h:
    w=csv.DictWriter(h,list(a[0])+['release'],lineterminator='\n');w.writeheader()
    for r in a:w.writerow({j:round(v,7)if isinstance(v,float)else v for j,v in r.items()}|{'release':0})
a=read(C,'rev-metal')
M=sum(float(r['kg'])for r in a)
assert 7.14<M<7.16
delta=[]
for ax in ('kg','x','y','z'):
 def mom(y):return sum(float(r['kg'])*(1 if ax=='kg' else float(r[ax]))for r in y)
 delta.append(mom(a)-mom(read(C,'metal')))
r1=[]
for r in read(o,'g46_mass'):
 if r['model']!='bilinear times1.5':continue
 for shoulder in (80,90):
    add=.43 if shoulder==90 else 0.
    old=float(r['kg']);m=old+delta[0]+add
    x,y,z=[(old*float(r[k])+p+q*add)/m for k,p,q in zip('xyz',delta[1:],(-12.6,-263,930))]
    frac=(1+abs(x+13)/189)*(1+abs(y)/236)*1.5/4
    tau=1.5*m*9.80665*frac*math.sqrt(2*.0675*.00635-.00635**2)
    drag=.055*.0675*1.5*m*9.80665
    r1.append(dict(pose=r['pose'],mode=r['mode'],shoulder=shoulder,support=M,mass=m,mass_if_hub_included=m-.128153497,x=x,y=y,z=z,Nm_partial=tau+drag/4,Nm_one=tau+drag,margin_one=23.6-tau-drag))
write('offset_roller',r1)
g=bounds(read(C,'rev-gear'));h=bounds(read(C,'rev-drivers'))
b=zipfile.ZipFile(sys.argv[4]);v=list(csv.DictReader(b.read('hardware/electrical/ee46/gauges/parts.csv').decode().splitlines()))
R=[]
for kind,t in [('installed',g),('tool',h)]:
 for p in v:
    x,y,z,X,Y,Z=map(float,p['bounds'].split())
    dist=500 if p['group']in('cart','fixture','cap')else 0
    hits=[j for j,(u,w,a,U,W,A)in t.items()if min(U,X+dist)>max(u,x) and min(W,Y)>max(w,y)and min(A,Z)>max(a,z)]
    R.append(dict(mode=kind,group=p['group'],part=p['id'],sweep_mm=dist,flags=len(hits),first=hits[:1]))
write('offset_gauges',R)
print('roller',len(g),len(h),sum(i['flags']for i in R),M,'added kg',delta[0])

import numpy as np
s=zipfile.ZipFile(sys.argv[3])
def snap(k):return bounds(list(csv.DictReader(s.read('snap/'+k+'.csv').decode().splitlines())))
zone=bounds(read(C,'zone'));scene={k:t for k,t in zone.items()if k not in snap('pod')}|g
ref=bounds(read(C,'rev-vehicle'))
assert ref.keys()==scene.keys() and max(abs(u-v)for k,bx in scene.items()for u,v in zip(bx,ref[k]))<.0001
ob=scene|{'driver_'+k:v for k,v in h.items()}|{'access_'+k:v for k,v in snap('access').items()}
ob={k:b for k,b in ob.items()if b[2]<200 and b[5]>35 and b[1]<158 and b[4]>-158}
D='D24_exclusion'
def candidates(shape,ob):
 dx,dy,dz=shape
 dims=tuple(np.array([540,316,160])-shape+1)
 if min(dims)<=0:return 0,0,None
 v=np.zeros(dims,dtype=bool)
 for k,(x,y,z,X,Y,Z)in ob.items():
    a=np.floor(np.array([x,y,z])-shape+[270,158,-35]+1e-5).astype(int)+1
    h=np.ceil(np.array([X,Y,Z])+[270,158,-35]-1e-5).astype(int)
    a=np.maximum(a,0);h=np.minimum(h,dims)
    if np.all(h>a):v[a[0]:h[0],a[1]:h[1],a[2]:h[2]]=1
 count=np.size(v)-np.count_nonzero(v)
 return int(np.size(v)),int(count),(np.array(np.unravel_index(int(np.argmin(v)),dims))+[-270,-158,35]).tolist() if count else None

a=[]
sizes={'N10':(252,87,87),'N10_min_guard':(262,97,97),'H20':(282,166,74),'H20_guard':(300,180,89),'N20_body':(282,186,99)}
for name,(x,y,z)in sizes.items():
 for rotation,xyz in [('axial',(x,y,z)),('cross',(y,x,z))]:
  for version,objects in [('intact',ob),('diagnostic omit D24',{k:r for k,r in ob.items()if k!=D}),('no tools',{k:r for k,r in ob.items()if k in scene})]:
    n,c,p=candidates(xyz,objects)
    a.append(dict(pack=name,orientation=rotation,mode=version,size_xyz=' '.join(map(str,xyz)),grid=n,free=c,first_min_corner=p))
write('offset_space',a)

print('offset open',[(x['pack'],x['mode'],x['free'])for x in a if x['free']])
