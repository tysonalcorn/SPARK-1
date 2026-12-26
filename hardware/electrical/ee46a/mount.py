"""Working G46 comparison using the exact inputs in snapshot. Does not substitute an approved wheel system."""
from pathlib import Path
import csv,sys,zipfile,math,hashlib,numpy as np
o=Path(sys.argv[1]);s=zipfile.ZipFile(sys.argv[3]);G=Path(__file__).resolve().parent/'snapshot'
def read(n):return list(csv.DictReader((G/(n+'.csv')).open()))
def out(n,a):
 with (o/(n+'.csv')).open('w',newline='')as f:
    w=csv.DictWriter(f,list(a[0])+['release'],lineterminator='\n');w.writeheader()
    for r in a:w.writerow({k:round(v,7)if isinstance(v,float)else v for k,v in r.items()}|{'release':0})
def boxes(rows):return {r['id']:[float(x)for x in r['bounds'].split()]for r in rows}
def data(k):return list(csv.DictReader(s.read('snap/'+k+'.csv').decode().splitlines()))
zone=boxes(read('zone'));g0=boxes(data('pod'));g=boxes(read('gear'));drivers=boxes(read('drivers'));m16=boxes(data('access'))
assert len(zone)==1992 and len(set(g0)&set(zone))==50
scene={k:b for k,b in zone.items()if k not in g0}|g
assert 'D24_exclusion'in scene and 'H20'in scene
D='D24_exclusion'
ob=scene|{'tool_'+k:v for k,v in drivers.items()}|{'oldtool_'+k:v for k,v in m16.items()}
ob={k:b for k,b in ob.items()if b[2]<200 and b[5]>35 and b[1]<158 and b[4]>-158}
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
out('g46_space',a)
def mvec(row,m):return [m]+[float(row[ax])*m for ax in 'xyz']
def add(items):return [sum(v)for v in zip(*items)]
def weight(c):return add([mvec(r,float(r['g'])/1000)for r in read(c)])
a23=weight('L23-centres');a24=weight('centres')
t=add([mvec(q,float(q['kg']))for q in read('metal')])
u=add([mvec(q,float(q['kg']))for q in data('support_mass')])
print('counts',len(zone),len(g),len(scene),len(drivers));print('masses',a23,a24,t,u)
assert abs(a23[0]-4.654805)<.00001
x=[]
for line in csv.DictReader((o/'substitution.csv').open()):
 if float(line['bay'])!=20 or float(line['wheel_each'])!=5:continue
 base=mvec({k:line['H20_'+k]for k in 'xyz'},float(line['EE46_L23_H20']))
 for policy in ('floor_only','retain_remainder'):
    ref= [5.3,5.3*26,0,5.3*85.5] if policy=='floor_only'else u
    M,X,Y,Z=add([base,t,[-p for p in ref],a24,[-p for p in a23]])
    X/=M;Y/=M;Z=(Z+16.5*.063)/M
    load=(1+abs(X+13)/189)*(1+abs(Y)/236)*1.5/4
    for model,frac in [('bilinear times1.5',load),('concentrated',.7)]:
        common=M*9.80665*1.5
        tau=common*frac*math.sqrt(2*.0675*.00635-.00635**2)
        drag=.055*.0675*common
        x.append(dict(pose=line['pose'],mode=policy,kg=M,if_catalog_hub_included=M-.128153497,z_same_hub_center=(M*Z-.128153497*903.032811)/(M-.128153497),x=X,y=Y,z=Z,old_metal=u[0],new_metal=t[0],old_head=a23[0],
         working_head=a24[0],old_floor=5.3,assumed_bay=20,model=model,normal_fraction=frac,
         Nm_shared=tau+drag/4,Nm_one=tau+drag,margin_one=23.6-tau-drag,
         lost_corner_signed_mm=-(abs(X+13)/189+abs(Y)/236)/math.hypot(1/189,1/236)))
out('g46_mass',x)
print('park',x[0])
# Preserve installation heights separately from swept tooling. Motor service tools exceed the low chassis band.
sep=[]
e=zipfile.ZipFile(sys.argv[4])
for key,parts in [('drive installed',g),('new drivers',drivers),('station tool and mate',m16)]:
 top=max(r[5]for r in parts.values())
 for grp in ['cart','cap','shoe support','bed','fixture','bank','rackAM','rackHC','rackB5']:
    rows=[q for q in csv.DictReader(e.read('hardware/electrical/ee46/gauges/parts.csv').decode().splitlines())if q['group']==grp]
    b=boxes(rows)
    bottom=min(r[2]for r in b.values());pairs=[]
    for i,r in b.items():
     for j,w in parts.items():
        if all(min(r[d+3],w[d+3])>max(r[d],w[d])+.0001 for d in range(3)):pairs.append(i+'/'+j)
    sep.append(dict(set_name=key,group=grp,top=top,bottom=bottom,z_gap=bottom-top,bounds_flags=len(pairs),first=pairs[:1]))
out('g46_service',sep)
print('flags',[r for r in sep if r['bounds_flags']])
