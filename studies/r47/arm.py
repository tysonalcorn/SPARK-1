"""Cross-plane check. Run from review root with CadQuery. No control or command functions."""
import csv,hashlib,io,math,zipfile
import cadquery as cq
from pathlib import Path
def data(n,s):
 b=(Path('inputs')/n).read_bytes()
 assert hashlib.sha256(b).hexdigest()==s
 return b
G=zipfile.ZipFile(io.BytesIO(data('SPARK-1-G43-frozen.zip','ac8ea8e0e717e01f552190f4a90d2317de55952029eaefe1f9ec0bf8b71cbfcd')))
def tbl(b):return list(csv.DictReader(io.StringIO(b.decode())))
def rows(n):return tbl(G.read('studies/g43/results/'+n+'.csv'))
parts=tbl(data('parts.csv','a953e1f41f9327ae8f9dc97c0417ffbbfe2c22795593163bc8547ecd3f5d9a50'))
with zipfile.ZipFile(io.BytesIO(data('assembly.zip','ea5aa8b956abfd7414cc8233b25ba882d7dbc81c5b91636df28d951291dd7ccc'))) as z:
 shape=cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids()
arm={p['id']:s for p,s in zip(parts,shape,strict=True)if p['module']=='06-arm'}
labels={r['part']:r for r in rows('joint_parts')}
z={r['id']:r for r in tbl(Path('zledger.csv').read_bytes()) if r['group']=='arm'}
assert set(labels)==set(arm) and set(arm)-set(z)=={'G23_palm'}
def center(k):
 s=arm[k]
 c=s.BoundingBox().center if k.endswith('_gauge') else s.Center()
 return (c.x,c.z)
def sub(p,q):return (p[0]-q[0],p[1]-q[1])
def unit(v):return tuple(k/math.hypot(*v)for k in v)
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def perp(v):return -v[1],v[0]
joints=[center('G28_'+joint+'_gauge')for joint in 'SEW']
S=joints[0]
def dirs(joints,hand):
 return [unit(sub(joints[i+1],joints[i])) for i in range(2)]+[hand]
rest=dirs(joints,unit(sub(center('G23_palm'),joints[2])))
buckets=[[],[],[]]
for name,item in labels.items():
 j=int(item['link'])
 if j<0:continue
 c=center(name);v=rest[j]
 r=sub(c,joints[j])
 lx,lz=dot(r,v),dot(r,perp(v))
 assert abs(lx-float(item['local_x_mm']))<.0001 and abs(lz-float(item['local_z_mm']))<.0001
 mass=None if name=='G23_palm' else float(z[name]['mass_kg'])
 buckets[j].append((lx,lz,mass,c))
print('Geometry-checked movable records by G43 link group',list(map(len,buckets)))
def calc(row):
 typ=row['task'];cx,cz,x,m,tag=[float(row[k])for k in ('x_mm','z_mm','payload_kg','missing_gripper_kg','angle_deg_or_stroke_mm')]
 w=(cx-136,cz-32) if typ=='button' else (cx-115,cz-(17 if typ.startswith('pull') else 0))
 rel=sub(w,S)
 r=math.hypot(*rel); v=unit(rel);u=perp(v)
 q=(r*r+315**2-305**2)/(2*r)
 a=math.sqrt(max(0,315**2-q*q))
 elbow=tuple(S[t]+q*v[t]-a*u[t]for t in (0,1))
 J=[S,elbow,w];axes=dirs(J,(1,0))
 idx='SEW'.index(row['joint']);pivot=J[idx]
 assert math.hypot(*sub(pivot,(float(row['x_joint']),float(row['z_joint']))))<.0002
 tor=0; dzmoment=0
 for j in range(3):
  for lx,lz,mass,co in buckets[j]:
   rx,rz=axes[j]
   x1=J[j][0]+lx*rx-lz*rz
   z1=J[j][1]+lx*rz+lz*rx
   kg=m if mass is None else mass
   if j>=idx:tor+=kg*(x1-pivot[0])*.00980665
   dzmoment+=kg*(z1-(450 if mass is None else co[1]))/1000
 assert abs(tor-float(row['gravity_Nm']))<.00002
 F=22.2*math.cos(math.radians(tag)) if typ.startswith('pull') else 5 if typ=='button' else 0
 V=5 if typ=='pull_plus_vertical' else 0
 fixed=abs(tor+x*(cx-pivot[0])*.00980665)+V*abs(cx-pivot[0])/1000
 need=1.5*(fixed+F*abs(cz-pivot[1])/1000)
 assert abs(need-float(row['demand_1p5_Nm']))<.00002
 return need,dzmoment
out=[]
for r in rows('joint_demand'):
 need,dz=calc(r)
 out.append((r['task'],float(r['missing_gripper_kg']),float(r['payload_kg']),r['joint'],need,dz,float(r['angle_deg_or_stroke_mm']),float(r['z_mm'])))
print('Independently solved gravity and contact cases',len(out))
for name in ('pull','pull_plus_vertical','button','extended'):
 series=[t for t in out if t[0]==name and t[1]==.25 and (name!='extended' or t[2]==.5)]
 print(name,'max Nm for 250g hand',[round(max(t[4]for t in series if t[3]==j),4) for j in 'SEW'],'E above 9.6',sum(t[4]>9.6 for t in series if t[3]=='E'),'of',len(series)//3)
 group=[t for t in series if t[3]=='E']
 print('Additional moment vs parked plus hand allowance at 450:',min(t[5]for t in group),max(t[5]for t in group))
 # Replace elbow and wrist envelope endpoints by the gauge-axis assumption in the posed comparison.
 correction=sum(float(z[n]['mass_kg'])*(float(z[n]['new_max'])-center(n)[1])/1000 for n in ('G28_E_gauge','G28_W_gauge'))
 for p,kg in [('B60',12.5),('N60',16.6)]:
  gross=60+18.69202994562793+kg+10+group[0][2]
  m=8.71989148307397+kg*.16+1.5+group[0][2]*.63+max(t[5]for t in group)-correction
  print(p,'example high Z (mm) with elbow/wrist centered',round(300+1000*(m-11.82)/gross,3),'needed reduction at 940 kg',round((m-11.82)/.64,3))
print('A duty pose comparison. Arm contact, actuator dwell, thermal, cable and arrest remain unverified.')

