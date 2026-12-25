"""Offline cold transfer clearances. No load ratings or fabrication data."""
import sys
from pathlib import Path
from bay import inputs,box,bounds,sep,write

src=Path(sys.argv[1])
out=Path(sys.argv[2]).resolve()
assert __debug__ and not out.is_relative_to(Path(__file__).resolve().parents[3])
out.mkdir(exist_ok=False,parents=True)
r,aux,rows=inputs(src)
# In the 1970-obstacle composite, remove L1 leaf and its eight fasteners.
o={k:q for k,q in r.items() if not k.startswith(('T8_L1_leaf','T9_L1_leaf','trim_T9_L1_leaf'))}
o.update({k:q for k,q in aux.items() if k in ('tie1','tie-1')})
assert len(o)==1963,len(o)
lim={k:bounds(v) for k,v in o.items()}
tests=[]
pairs=[]


def test(name,ext,allow=0,pull=0,tilt=0):
    x,X,y,Y,z,Z=ext
    q=box(x-allow,X+allow+pull,y-allow,Y+allow,z-allow,Z+allow+tilt)
    b=bounds(q)
    d=8
    fail=0
    for k,s in o.items():
        if sep(b,lim[k])>=8:
            continue
        gap=q.distance(s)
        v=sum(abs(h.Volume()) for h in q.intersect(s).Solids()) if sep(b,lim[k])<0 else 0
        d=min(d,gap)
        fail+=int(v>1e-5)
        pairs.append([name,allow,pull,tilt,k,gap,v])
    tests.append([name,*ext,allow,pull,tilt,len(o),fail,d])


for name,ext in [('body',(-115,131,-59,59,235,399)),('wing',(-84,137,59,100,270,359))]:
    for a in (0,2,3):
        for dz in (0,1,2):
            test(name,ext,a,500,dz)
for a in (0,2,3):
    test('receiving_surface',(90,670,-53,53,212,235),a)
    test('tongue_insert',(90,670,-53,53,210,233),a)
    test('backup_shelf',(85,672,-57,57,204,210),a)
    test('load_tool',(127,360,61,101,268,302),a)
    # Separate access stages and relocated septum in the unbuilt wing.
    test('load_access287',(127,360,61,101,270,304),a)
    test('charge_access333',(127,360,61,101,314,352),a)
    test('charge_tool',(127,360,61,101,309,347),a)
# Vertical support is a swept reservation. No guide or follower assembly claimed.
test('receiver_vertical_sweep',(90,670,-53,53,210,235),2)
test('receiver_overtravel',(90,670,-53,53,210,237),2)
# The Minkowski box bounds any rotation about cartridge centre within this angle.
from math import sin,radians
for angle in (.25,.5,1):
    error=2+2*193*sin(radians(angle)/2)
    test('body_err_deg_'+str(angle),(-115,131,-59,59,235,399),error,500,0)
    test('wing_err_deg_'+str(angle),(-84,137,59,100,270,359),error,500,0)
write(out,'cold-clearance','object xmin xmax ymin ymax zmin zmax outward_mm pull_mm rise_mm obstacles clashes gap_capped_8mm',tests)
write(out,'cold-pairs','object outward_mm pull_mm rise_mm obstacle gap_mm volume_mm3',pairs)
# A frame-support line x=62 mm is supplemented BEFORE transfer. Disallow any unrestrained travel.
area=2*(.246*.118+.246*.164+.118*.164)+2*(.221*.041+.221*.089+.041*.089)
cart=area*.0015*2700
mass=4.5+cart+.5
rows=[]
for x in range(501):
    cg=8+x
    rows.append((x,cg,62-cg,max(0,min(131+x,670)-max(90,x-115)),
                 max(0,cg-62)*mass*9.81/1000,cart,mass))
write(out,'transfer','pull_mm CG_uniform_mm frame_margin_mm transfer_overlap_mm lost_receiver_Nm shell_kg total_trial_kg',rows)
print(len(o),cart,mass,tests[3],tests[-9:-5])
