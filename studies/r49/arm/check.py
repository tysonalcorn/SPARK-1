# SPDX-License-Identifier: MIT
"""Digital sensitivity only. Python 3.11+, CadQuery 2.7. Run from any location."""
from pathlib import Path
import csv, hashlib, io, math, zipfile
import cadquery as cq

def package(file, digest):
    raw=file.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==digest
    return zipfile.ZipFile(io.BytesIO(raw))

z=package(Path(__file__).resolve().parents[1]/'inputs'/'SPARK-1-G45-frozen.zip',
          'da3f706ebae9e1cf98c349aaa32c97afa5fd4eb3ab9d8dd4dc1f4633a0428136')
def rows(name):
    return list(csv.DictReader(z.read('studies/g45/'+name+'.csv').decode().splitlines()))
def cad(name):
    stem='results/'+name
    solids=cq.Shape.importBrep(io.BytesIO(z.read('studies/g45/'+stem+'.brep'))).Solids()
    tab=rows(stem)
    assert len(solids)==len(tab)
    assert all(t.isValid() and abs(t.Volume()-float(row['mm3']))<.001 for t,row in zip(solids,tab))
    print(name,len(tab),'reimported BREP solids')
    return {r['id']:t for r,t in zip(tab,solids)}
def common(a,b):
    return sum(abs(p.Volume()) for p in a.intersect(b).Solids())

t=cad('tray_pair')
u=cad('holder_pair')
obj=t['ordinary']
for key in ('hi','lo'):
    j=t[key]
    arcs=[f for f in j.Faces() if f.geomType()=='CYLINDER']
    print(key,'curved height/chord/area mm,mm,mm2',round(max(f.BoundingBox().zlen for f in arcs),4),
          round(max(f.BoundingBox().ymax for f in arcs)-min(f.BoundingBox().ymin for f in arcs),4),
          round(sum(f.Area() for f in arcs),3))
    print('Tray interference mm3 at nominal, Y+0.5 and 1 degree tilt through grip center',
          [round(common(j,p),4) for p in (obj,obj.translate((0,.5,0)),obj.rotate((265,-263,523),(265,-262,523),1))])
    print('T interference mm3 at Y+0.5/0.6 and yaw 1/2/3 deg about T center',
          [round(common(u[key],p),4) for p in [u['T'].translate((0,y,0)) for y in (.5,.6)]
           +[u['T'].rotate((137,-263,0),(137,-263,1),a) for a in (1,2,3)]])
print('Palm gap mm; uniform cylinder CoM below grip mm',round(obj.distance(t['body']),4),round(523-obj.Center().z,4))
print('Grip normal per jaw N at mu=.25, factor 1.5, tray 250/500 g (+0.3 m/s2) then door 22.2 N + 5 N',
      [round(3*f,3) for f in (.25*10.10665,.5*10.10665,math.hypot(22.2,5))])

# Independent mass reduction from public G44 arm_mass.csv, elbow 80 adverse (skin station 169),
# plus cheek.csv inserts. Values are kg, local first moment kg mm and radial sum kg mm.
# S/E/W centroids are collinear to <1e-7 mm. Keep the full upper radial sum exactly.
L=[(.97459155,201.03549618,201.87625382),(2.23503501,217.14215183,218.10434463),
   (.919416856089,76.12971859,76.32028330)]
bolt=sum(float(r['kg']) for r in rows('input/adders') if 'bezel_arm_M3' in r['id'])
K=101*.096*.52
def arm(x,z,p,m,tip=174,insert=.015,force=0.,down=0.,acc=.30):
    # Shoulder-centered, planar. Lower elbow from circle intersection. mm, N, kg.
    dx=x+12.6-174*math.cos(p)
    dz=z-930-174*math.sin(p)
    d=math.hypot(dx,dz)
    along=(315**2+d*d-305**2)/(2*d)
    rise=math.sqrt(315**2-along**2)
    ex,ez=(dx*along+dz*rise)/d,(dz*along-dx*rise)/d
    def extend(l): return dx+l*math.cos(p),dz+l*math.sin(p)
    sx,sz=extend(tip)
    px,pz=extend(194)
    bx,bz=ex+(dx-ex)*223/305,ez+(dz-ez)*223/305
    m0,m1,m2=L
    X=ex/315*m0[1]+ex*m1[0]+(dx-ex)/305*m1[1]+dx*m2[0]+math.cos(p)*m2[1]
    X+=bolt*bx+insert*px+m*sx
    gravity=abs(X)*9.80665
    contact=abs(z-930)*force+abs(x+12.6)*down
    # Norm of vector sum <= sum of norms <= sum of lengths along the chain.
    same=m0[2]+bolt*math.hypot(bx,bz)+insert*math.hypot(px,pz)+m*math.hypot(sx,sz)
    low=same+math.hypot(ex*m1[0]+(dx-ex)*m1[1]/305,ez*m1[0]+(dz-ez)*m1[1]/305)
    low+=math.hypot(dx*m2[0]+math.cos(p)*m2[1],dz*m2[0]+math.sin(p)*m2[1])
    # Additional Cauchy upper bound via G44 moment sums m*r^2 in kg mm^2.
    r1sq=315**2*m1[0]+51144.20346734459+2*(ex*(dx-ex)+ez*(dz-ez))*m1[1]/305
    r2sq=d*d*m2[0]+7753.350306794615+2*(dx*math.cos(p)+dz*math.sin(p))*m2[1]
    high=same+min(math.sqrt(m1[0]*r1sq)+math.sqrt(m2[0]*r2sq),315*m1[0]+m1[2]+d*m2[0]+m2[2])
    return [1.5e-3*(gravity+contact+acc*q) for q in (low,high)]

reach=rows('results/reach')
for r in reach:
    lo,hi=arm(float(r['x']),float(r['z']),math.radians(float(r['pitch'])),float(r['mass']))
    assert lo-1e-6<=float(r['S_Nm'])<=hi+1e-6
    assert abs(float(r['S_A'])-float(r['S_Nm'])/K)<1e-6
print('Shoulder torque brackets and current verified',len(reach))
for mass in (.1,.25,.5):
    grid=[i for i in range(420,781,5)]
    xmax=max(i for i in grid if arm(i,930,0,mass)[1]<=5*K)
    assert all(arm(i,930,0,mass)[0]>5*K for i in grid if i>xmax)
    print('Level kg, last screened below 5 A on sampled grid, at X781 torque brackets TCP vs uniform cylinder CoM',
          mass,xmax,*[[round(v,4) for v in arm(781,930,0,mass,offset)] for offset in (174,197.5)])
    points=[(265,523),(265,558),(265,608),(325,667),(385,737),(420,797),(475,843)]
    grid=[(x+(u-x)*f/10,z+(v-z)*f/10) for (x,z),(u,v) in zip(points,points[1:]) for f in range(10)]+points[-1:]
    bounds=[arm(x,z,-math.pi/2,mass,197.5) for x,z in grid]
    print('Tray peak shoulder Nm with 15 g at modeled tip and uniform cylinder',*[round(max(p),4) for p in zip(*bounds)])
    print('Tray G45 remote allowance screen Nm/A',
          [(float(r['request']),float(r['A'])) for r in rows('results/actuation') if r['joint']=='S' and r['task']=='tray' and float(r['payload'])==mass])
base=arm(631,1016,0,0,insert=0,force=22.2,acc=0)[0]
print('22.2 N pull, incl bolt delta. Shoulder torque Nm, proxy A at 0/5/10 N downward',
      [(round(base+f*.6436*1.5,4),round((base+f*.6436*1.5)/K,4)) for f in (0,5,10)])
print('Downward N consuming shoulder residual at proxy 5 A',round((5*K-base)/(.6436*1.5),4))
