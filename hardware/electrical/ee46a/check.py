import csv,numpy as np,math,io,zipfile,sys,re,hashlib
from pathlib import Path
from collections import Counter
import cadquery as cq
cq.Shape._bool_op.__defaults__=(False,)
o=Path(sys.argv[1]);o.mkdir(exist_ok=True)
def out(k,a):
 with (o/(k+'.csv')).open('w',newline='')as f:
    w=csv.DictWriter(f,list(a[0])+['release'],lineterminator='\n');w.writeheader()
    for r in a:w.writerow({k:round(v,7)if isinstance(v,float)else v for k,v in r.items()}|{'release':0})
def Z(path,h):
 assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==h
 return zipfile.ZipFile(path)
g=Z(sys.argv[2],'da3f706ebae9e1cf98c349aaa32c97afa5fd4eb3ab9d8dd4dc1f4633a0428136')
s=Z(sys.argv[3],'1bc1e25a1f115f00b5fe2d4f2fab4088db630c99d20f3a9431ee4a3d27f211f2')
e=Z(sys.argv[4],'b8b26bab458fc028f82e3b27d27b244fb20979f540132eec37e2b8e796cb25ae')
b=Z(sys.argv[5],'341bc3c9f2fc725691437a7895e01a3f3fffe8486c7d9adf4416324fbd5c22b6')
G='studies/g45/results/';E='hardware/electrical/ee46/'
def csvread(z,k):return list(csv.DictReader(z.read(k+'.csv').decode().splitlines()))
for k in ('pod.brep','pod.csv','access.brep','access.csv','support_mass.csv'):assert g.read(G+k)==s.read('snap/'+k)
assert hashlib.sha256(s.read('snap/joint.zip')).hexdigest()=='b62204d3262c0a17256b0520f5e95168b5c812062b4e3aaf031b062f19f9e0ad'
def norm(k):return re.sub(r'^G44_','',re.sub(r'^\d+-','',k)).replace('USB_grip','top_handle')
def box(shape):
 a=shape.BoundingBox()
 return [a.xmin,a.ymin,a.zmin,a.xmax,a.ymax,a.zmax]
def solids(z,k):return cq.Shape.importBrep(io.BytesIO(z.read(k))).Solids()
info={r['id']:r for r in csvread(g,G+'overview')}
ee={norm(k):q for k,q in zip(b.read('order.txt').decode().splitlines(),solids(b,'assembly.brep'),strict=True)}
ga={r['id']:q for r,q in zip(csvread(g,G+'access'),solids(g,G+'access.brep'),strict=True)}
gb={r['id']:q for r,q in zip(csvread(g,G+'overview'),solids(g,G+'overview.brep'),strict=True)}
assert len(info)==1985 and len(ee)==2024 and len(set(info)&set(ee))==1949
change=[]
for k in sorted(set(info)|set(ee)):
 both=k in info and k in ee
 delta=max(abs(x-y)for x,y in zip(box(ee[k]),box(gb[k])))if both else None
 v=abs(ee[k].Volume()-gb[k].Volume())if both else None
 same=both and delta<.005 and v<.01
 change.append(dict(key=k,group=info[k]['group']if k in info else 'new',delta_bound_mm=delta,delta_volume_mm3=v,
   status=('match'if same else 'changed') if both else ('replace'if k in info else 'install')))
out('geometry',change)
print('maps',Counter(r['status']for r in change),[r['key']for r in change if r['status']=='changed'][:14],flush=True)
sizes={'N10':(252,87,87),'N10_min_guard':(262,97,97),'H20':(282,166,74),'H20_guard':(300,180,89),'N20_body':(282,186,99)}
# Evaluate every integer translation by subtracting blocked x intervals for each (Z,Y) station.
D='D24_exclusion'
ob={k:box(q)for k,q in (ee|ga).items() if box(q)[2]<200 and box(q)[5]>35 and box(q)[1]<158 and box(q)[4]>-158}
assert D in ob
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
cases=[]
for name,(x,y,z) in sizes.items():
 for rotation,xyz in [('axial',(x,y,z)),('cross',(y,x,z))]:
  for version,objects in [('intact',ob),('diagnostic omit D24',{k:r for k,r in ob.items()if k!=D})]:
    n,c,a=candidates(xyz,objects)
    cases.append(dict(pack=name,orientation=rotation,mode=version,size_xyz=' '.join(map(str,xyz)),grid=n,free=c,first_min_corner=a))
out('axial',cases)
print('clear',[(r['pack'],r['orientation'],r['mode'],r['free'])for r in cases if r['free']],flush=True)
# Direct Boolean checks on the centered H20 or N10 volume. Show which interfaces need reconsideration.
clashes=[]
for name,(x,y,z)in sizes.items():
 for cx in (-13,0,14,26):
    q=cq.Solid.makeBox(x,y,z,(cx-x/2,-y/2,133-z/2));bb=box(q)
    for k,v in ob.items():
        if all(min(v[i+3],bb[i+3])-max(v[i],bb[i])>.0001 for i in range(3)):
         ov=q.intersect(ee[k]if k in ee else ga[k]).Volume()
         clashes.append(dict(pack=name,center_x=cx,center_z=133,obstacle=k,type='keep-out'if k==D or k in ga else 'part',overlap_mm3=ov,interference=int(ov>.01)))
out('conflicts',clashes)
print('exact',len(clashes),[(r['obstacle'],round(r['overlap_mm3']))for r in clashes if r['pack']=='N10'and r['center_x']==14 and r['interference']],flush=True)
