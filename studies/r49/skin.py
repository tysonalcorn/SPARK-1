"""Independent size, visual ledger, shell and service-gauge checks. Digital only."""
from cad import *
from OCP.BRepAdaptor import BRepAdaptor_Surface
import numpy as np
from collections import Counter
v=A()
vis={r['root']:ast.literal_eval(r['view'])for r in table('S45-visibility.csv')}
assert set(vis)==set(v)
print('Physical appearances, classified omissions',sum(map(bool,vis.values())),[k for k,x in vis.items()if not x])
print('S45 visibility records, cutaway suppressions',sum(map(len,vis.values())),sum(sum(s[1]for s in x)for x in vis.values()))
print('Physical central iris LED count',sum(k.startswith('H9_GV_led_')for k in v))
print('Maximum height',max((bounds(t)[5],k)for k,t in v.items()))
q=v['J23_shell0']
radii={(round(p.Z,4),round(math.hypot(p.X,p.Y),4))for p in q.Vertices()}
print('Guard elevations, maximum vertex radius',[(z,max(r for h,r in radii if h==z))for z in [894,922,925,952,955,970.7,978.4]])
prior=model('L22-joint.zip')
r0=max(math.hypot(p.X,p.Y)for k,t in prior.items()if k.startswith(('N9_','G2_'))for p in t.Vertices())
R=max(s.Radius() for k,t in prior.items() if k.startswith(('N9_','G2_')) for f in t.Faces() if f.geomType()=='CYLINDER' for s in [BRepAdaptor_Surface(f.wrapped).Cylinder()] if abs(s.Axis().Direction().Z())>.9999 and math.hypot(s.Location().X(),s.Location().Y())<.01)
print('Old furthest retired hardware radius',r0)
print('Previous barrel diameter mm',R*2,'reduction at waist %',(1-121.5/R)*100,'foot %',(1-149.5/R)*100)
assert {k for k in prior if k.startswith('H9_GV_led_')}=={k for k in v if k.startswith('H9_GV_led_')}
print('Max LED shift mm',max((v[k].Center()-prior[k].Center()).Length for k in v if k.startswith('H9_GV_led_')))
# Cable diameter from cylindrical face geometry. A slab through the switchback excludes both open ends.
wire=v['1705-S25_line']
cover=v['S45_keel']
X=bounds(cover)[3]
slab=cq.Solid.makeBox(X+400,450,900,(-400,-400,0))
d=sorted(set(round(BRepAdaptor_Surface(f.wrapped).Cylinder().Radius(),6)for f in wire.Faces()if f.geomType()=='CYLINDER'))
print('Wire radii mm',d)
area=math.pi*2.4**2
full=vol(wire)/area
part=vol(wire.intersect(slab))/area
print('Cable full volume-equivalent mm, rearward of cover mouth at X, share, balance, minimum gap mm',full,X,part,part/full,full-part,wire.distance(cover))
for shift in (.28,.285,.30,.5):
 val=[touch(cover.translate((shift,0,shift)),v['S45_M4x30_'+str(i)])for i in range(4)]
 print('Coupled XZ displacement per axis, overlaps at fitted M4',shift,val)
# Mesh topology independent of the source slicer.
meshes=zipfile.ZipFile(io.BytesIO(l.read('oriented.zip')))
for r in table('plates.csv'):
 n=r['id'];data=meshes.read(n+'.stl')
 assert hashlib.sha256(data).hexdigest()==r['mesh_sha256']
 raw=np.frombuffer(data,dtype=np.dtype([('n','<3f'),('xyz','<f4',(3,3)),('attrib','<u2')]),offset=84)
 p=raw['xyz'].astype(float)
 area_vec=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
 assert np.linalg.norm(area_vec,axis=1).min()>0
 volume=np.sum(area_vec*p[:,0])/6
 c=Counter((tuple(a),tuple(b))for face in p for a,b in zip(face,np.roll(face,-1,axis=0)))
 assert all(x==1 and c[b,a]==1 for (a,b),x in c.items())
 print(n,len(p),'triangles. STL span, mm3, CAD mm3',np.ptp(p.reshape(-1,3),axis=0),volume,vol(v[n]))
print('Four reported jobs total g, sec, minimum edge mm',*[sum(float(r[k])for r in table('plates.csv'))for k in ('total_g','seconds')],min(float(r['edge_after_half_mm'])for r in table('plates.csv')))
pairs=table('draft-pairs.csv')
print('Originals',len(pairs),'distinct undirected',len(set(tuple(sorted((r['source'],r['obstacle'])))for r in pairs)))
results=[]
for r in pairs:
 a,b=r['source'],r['obstacle']
 results.append([a,b,vol(v[a].intersect(v[b]))])
save('stationary.csv','source obstacle overlap_mm3',results)
print('Stationary positive over 1e-4 mm3',sum(q[2]>1e-4 for q in results),'max',max(q[2]for q in results))

