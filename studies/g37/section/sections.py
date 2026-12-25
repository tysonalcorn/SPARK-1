"""G36 measured CAD sections, uncoupled and unsymmetric bending checks."""
from pathlib import Path
import sys,io,hashlib,csv,zipfile
from math import pi,sqrt
import cadquery as cq
import numpy as np
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp

if not __debug__:
    raise ValueError("Assertions required")
src,out=map(Path,sys.argv[1:3])
cap="cap" in sys.argv[3:]
if cap:out=out/"g37"
out.mkdir(parents=True,exist_ok=True)
E=69000.
F3=7.1*3*9.80665
archive=src/"results/station.zip"
assert hashlib.sha256(archive.read_bytes()).hexdigest()=="9687a0fd7013e5dfc8810e7debcb95ece929941226e51b1bd293c5a248bbbb35"
def write(filename,rows):
    with (out/(filename+".csv")).open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
        w.writeheader()
        for row in rows:
            w.writerow({k:round(float(v),10) if isinstance(v,(float,np.floating)) else v for k,v in row.items()})

with zipfile.ZipFile(archive) as z:
    data=[r for r in csv.DictReader(z.read("station.csv").decode().splitlines())if r["view"]=="at_dock"]
    b=cq.Shape.importBrep(io.BytesIO(z.read("at_dock.brep"))).Solids()
    assert len(data)==len(b)
body={r["id"]:q for r,q in zip(data,b)}
q=body["cage_L"]
assert q.isValid() and abs(q.Volume()-900188.035767)<.001
cq.Shape._bool_op.__defaults__=(False,)
if cap:
    q=q.fuse(cq.Solid.makeBox(231,23,19,(82,80,210))).clean()
    assert q.isValid() and len(q.Solids())==1
    assert abs(q.Volume()-1001135.035767)<.001
seg=q.intersect(cq.Solid.makeBox(231,150,150,(82,0,200)))
assert seg.isValid() and abs(seg.Volume()-(279017+100947*cap-pi*(6**2*7+4**2*10)))<.001
def section(x,holes=True):
    # Nonoverlapping YZ patches. Coordinate sign is positive on cage_L.
    if x<140:
        return [(80,103,210 if cap else 229,248.5)]
    outer=103 if x<218 else 106
    r=[(80,outer,229,248.5),(70,outer,338,344)]
    if cap:r.append((80,103,210,229))
    if holes:
        for cx,cz,rad in [(157,283,6),(281,277,4)]:
            if abs(x-cx)<rad:
                a=sqrt(rad**2-(x-cx)**2)
                return r+[(96,outer,248.5,cz-a),(96,outer,cz+a,338)]
    return r+[(96,outer,248.5,338)]

def props(rs):
    u=np.array(rs,float)
    w=u[:,1::2]-u[:,::2]
    c=u[:,::2]+w/2
    a=w.prod(axis=1)
    cen=a@c/sum(a)
    d=c-cen
    C=(d.T*a)@d+np.diag(a@(w**2/12))
    ieff=C[1,1]-C[0,1]**2/C[0,0]
    return sum(a),cen,C,ieff

samples=[]
for x in [82.1,139.9,140.1,151.1,154,157,162.9,175,217.9,218.1,277.1,279,281,284.9,301,312.9]:
    f=q.intersect(cq.Face.makePlane(200,200,(x,100,285),(1,0,0)))
    gp=GProp_GProps()
    BRepGProp.SurfaceProperties_s(f.wrapped,gp)
    M=gp.MatrixOfInertia()
    Ccad=np.array([[M.Value(3,3),-M.Value(2,3)],[-M.Value(2,3),M.Value(2,2)]])
    a,c,C,I=props(section(x))
    assert abs(gp.Mass()-a)<.0001 and np.max(abs(Ccad-C))<.01
    assert np.max(abs(c-np.array(gp.CentreOfMass().Coord()[1:])))<.0001
    # Flexural stress sensitivity at section corners. Material around the
    # holes is discontinuous in YZ and receives no local strength credit.
    p=np.array([[y,z] for y0,y1,z0,z1 in section(x) for y in (y0,y1) for z in (z0,z1)])
    s=max(abs((p-c)@np.linalg.solve(C,[0,1000*(x-82)])))
    samples.append(dict(x_mm=x,area_mm2=a,y_mm=c[0],z_mm=c[1],Iy_mm4=C[1,1],Iz_mm4=C[0,0],
        Iyz_mm4=C[0,1],Ieff_mm4=I,loss_pct=100*(1-I/props(section(x,False))[3]),
        pieces=len(f.Faces()),nominal_MPa_1kN=s,release=0))
write("stations",samples)

def bend(name,n=64):
    xi,wt=np.polynomial.legendre.leggauss(n)
    spans=[82,140,151,163,218,277,285,313]
    results=[]
    for l,r in zip(spans,spans[1:]):
        C=0
        for x,w in zip((l+r+(r-l)*xi)/2,(r-l)*wt/2):
            if name=="strip":
                j=(23*19.5**3 if x<140 else 7*40**3)/12
            elif name=="ledge":
                j=23*(38.5 if cap else 19.5)**3/12
            else:
                j=props(section(x,name=="net"))[3]
            C+=w*(x-82)**2/(E*j)
        results.append(C)
    return dict(model=name,nose_mm_1kN=results[0]*1000,web_mm_1kN=sum(results[1:])*1000,
                total_mm_1kN=sum(results)*1000,total_mm_3g=sum(results)*F3,release=0)
comparison=[bend(k)for k in ["ledge","strip","gross","net"]]
assert abs(comparison[1]["total_mm_1kN"]*.2088537773-.3417068)<1e-7
assert abs(comparison[-1]["total_mm_1kN"]-bend("net",128)["total_mm_1kN"])<1e-7
write("bending",comparison)
print(seg.Volume(),comparison)

