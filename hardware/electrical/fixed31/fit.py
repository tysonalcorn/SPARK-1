"""Original fixed battery envelope study. MIT. No hardware interaction.

Run from the public project using Python 3.11+ and CadQuery 2.7.
Output is a separate scratch folder. No change to the source assembly.
"""
import argparse
import csv
import hashlib
import io
import itertools
import math
from pathlib import Path
import zipfile

import cadquery as cq

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PANELS = {'T8_L1_leaf', 'T8_L1_rear_L', 'T8_L1_rear_R'}
CAD = ROOT / "cad"
FIXED = {}
PARTS = {}
DENSITY = {}


def bounds(s):
    b = s.BoundingBox()
    return (b.xmin, b.ymin, b.zmin, b.xmax, b.ymax, b.zmax)


def gap(a, b):
    return max(max(a[i]-b[i+3], b[i]-a[i+3]) for i in range(3))


def box(x0, y0, z0, x1, y1, z1):
    return cq.Solid.makeBox(x1-x0, y1-y0, z1-z0, (x0, y0, z0))


def post(x, y, z, d, h):
    return cq.Solid.makeCylinder(d/2, h, (x,y,z))


def axial(x, y, z, d, h, sign):
    return cq.Solid.makeCylinder(d/2, h, (x,y,z), (sign,0,0))


def part(label, shape, density=0):
    assert label not in PARTS and shape.isValid() and len(shape.Solids()) == 1, label
    PARTS[label] = shape.Solids()[0]
    DENSITY[label] = density


def source():
    checks = {'parts.csv':'a953e1f41f9327ae8f9dc97c0417ffbbfe2c22795593163bc8547ecd3f5d9a50',
              'assembly.zip':'ea5aa8b956abfd7414cc8233b25ba882d7dbc81c5b91636df28d951291dd7ccc'}
    for name,h in checks.items():
        assert hashlib.sha256((CAD/name).read_bytes()).hexdigest() == h, name
    with (CAD/'parts.csv').open() as f:
        rows = list(csv.DictReader(f))
    with zipfile.ZipFile(CAD/'assembly.zip') as z:
        solids = cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids()
    assert len(rows) == len(solids) == 2033
    for i,(r,s) in enumerate(zip(rows,solids),1):
        assert int(r['position']) == i
        if r['module'] != '03-battery':
            FIXED[r['id']] = (s,tuple(map(float,r['bounds_mm'].split())))
    assert len(FIXED) == 1989


def cable(x, y, z, end, d):
    # Hypothetical paired breakout. Straight length, 36 mm bend, straight to plug.
    r = 36
    turn = 81-r
    mid = r/math.sqrt(2)
    path = (cq.Workplane('XY',origin=(0,0,z)).moveTo(x,y).lineTo(x,turn)
            .threePointArc((x+r-mid,turn+mid),(x+r,81)).lineTo(end,81).wire().val())
    return cq.Workplane('XZ',origin=(x,y,z)).circle(d/2).sweep(path).val()


def layout():
    # Maximum of the metric and imperial pack limits in the proposed orientation.
    part('maximum_pack', box(-110.11,-36.83,235,126.11,36.83,389.94))
    bed = box(-115,-58,228,131,58,231)
    for y in (-42,40):
        bed = bed.fuse(box(-113,y,231,129,y+2,261))
    for x in (-115,129):
        bed = bed.fuse(box(x,-42,231,x+2,42,261))
    for i in (-1,1):
        bridge = box(31,-56,393,48,56,396) if i==1 else box(-48,-56,393,-31,56,396)
        for j in (-1,1):
            x,y = i*38, j*50
            tag = ('aft' if i<0 else 'fore') + ('_L' if j>0 else '_R')
            upright = box(x-7,y-6,231,x+7,y+6,393)
            upright = upright.cut(post(x,y,230,5,14)).cut(axial(i*46,y,385,5,12,-i))
            part('post_'+tag,upright,2.70)
            ear = box(min(45*i,48*i),y-6,377,max(45*i,48*i),y+6,393)
            bridge = bridge.fuse(ear.cut(axial(44*i,y,385,5.6,5,i)))
            stud = axial(36*i,y,385,5,12,i).fuse(axial(48*i,y,385,9,5,i))
            part('cap_screw_'+tag,stud,7.85)
            for xx in (x,i*62):
                bed = bed.cut(post(xx,y,227,5.6,5))
            part('lower_screw_'+tag,post(x,y,223,9,5).fuse(post(x,y,228,5,14)),7.85)
            # T-nut and screw modeled as one occupied gauge. Thread detail omitted.
            nut = box(i*62-4.5,y-4.5,223.5,i*62+4.5,y+4.5,226.5)
            nut = nut.fuse(post(i*62,y,223,5,8)).fuse(post(i*62,y,231,9,5))
            part('slot_anchor_'+tag,nut,7.85)
        part('bridge_'+str(i),bridge,2.70)
    part('pan',bed,2.70)
    for name,z,d,h,tail in [('charge',284,4,22,91),('service',336,5.5,39,-24)]:
        length = 36 if name=='charge' else 54
        part(name+'_housing',box(tail,72,z-h/2,tail+length,90,z+h/2))
        for sign in (-1,1):
            part(name+'_tail_'+str(sign),cable(-81,36.83,z+sign*5,tail,d))
    # Inert divider, insulated parked battery-side guards. No claim of interlock.
    part('separator',box(21,64,304,137,100,307))
    part('charge_guard',box(127,68,269,134,94,299))
    part('service_guard',box(30,68,313,37,94,359))


def overlap(a,b):
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
    op = BRepAlgoAPI_Common()
    operation = a._bool_op((a,), (b,), op, False)
    return sum(abs(s.Volume()) for s in operation.Solids())


def record(case, category, name, a, key, b, g):
    vol = overlap(a,b) if g<1e-6 else 0.0
    dist = 0 if vol>1e-6 else a.distance(b)
    return [case,category,name,key,round(g,6),round(vol,6),round(dist,6)]


def external(case, name, obj, skip=()):
    rows = []
    b = bounds(obj)
    for key,(s,u) in FIXED.items():
        if key in skip:
            continue
        g = gap(b,u)
        if g<=2.001 or (name=='pan' and key in PANELS) or (case=='travel' and key in ('T8_L1_leaf','TR_hatch','J24_returnL1','T29_frame')):
            rows.append(record(case,'retained',name,obj,key,s,g))
    return rows


def compare():
    rows = []
    for name,p in PARTS.items():
        rows.extend(external('park',name,p))
    for (name,p),(key,q) in itertools.combinations(PARTS.items(),2):
        g = gap(bounds(p),bounds(q))
        if g<=2.001:
            rows.append(record('park','internal',name,p,key,q,g))
    for i,j in itertools.product((-1,1),repeat=2):
        tag = ('aft' if i<0 else 'fore') + ('_L' if j>0 else '_R')
        # Old vertical counterexample, and a full straight reach in from either end.
        rows.extend(external('vertical',tag,post(62*i,49*j,402,14,51)))
        tool = axial(53*i,50*j,385,14,205,i)
        rows.extend(external('closed_skin',tag,tool))
        rows.extend(external('skin_off',tag,tool,PANELS))
        for key,s in PARTS.items():
            g = gap(bounds(tool),bounds(s))
            if g<=2.001:
                rows.append(record('skin_off','internal',tag,tool,key,s,g))
    # Service pocket through a proposed cut in a temporary copy of the fore leaf.
    original = FIXED['T8_L1_leaf'][0]
    hole = (cq.Workplane('YZ',origin=(136,80.5,316)).rect(47,96)
            .extrude(20).edges('|X').fillet(4).val())
    changed = original.cut(hole)
    assert changed.isValid() and len(changed.Solids())==1
    for name,y0,y1,z0,z1,xx in [('charge',64,98,271,300,127),('service',62,99,312,360,30)]:
        tool = box(xx,y0,z0,253,y1,z1)
        for state,obj in [('blank',original),('window',changed)]:
            rows.append(record(state,'leaf',name,tool,'T8_L1_leaf',obj,gap(bounds(tool),bounds(obj))))
        rows.extend(external('window',name,tool,['T8_L1_leaf']))
        for key,s in PARTS.items():
            if key == name+'_guard':
                continue
            g=gap(bounds(tool),bounds(s))
            if g<=2.001:
                rows.append(record('window','internal',name,tool,key,s,g))
    # The small charge-only opening keeps the service socket behind the intact panel.
    cut=cq.Workplane('YZ',origin=(136,81,285)).rect(42,36).extrude(20).edges('|X').fillet(4).val()
    small=original.cut(cut)
    assert small.isValid() and len(small.Solids())==1
    for name,p in [('charge',box(127,64,271,253,98,300)),('service',box(30,62,312,253,99,360))]:
        rows.append(record('charge_only','leaf',name,p,'T8_L1_leaf',small,gap(bounds(p),bounds(small))))
    # Separate installed state. Service cap absent. One conservative full-length mate.
    mated={'mate':box(30,72,316.5,84,90,355.5)}
    for y in (76,84):
        k=36/math.sqrt(2)
        path=(cq.Workplane('XZ',origin=(0,y,0)).moveTo(84,336)
              .threePointArc((84+k,372-k),(120,372)).lineTo(120,418).wire().val())
        mated['return_'+str(y)]=cq.Workplane('YZ',origin=(84,y,336)).circle(2.75).sweep(path).val()
    for key,obj in mated.items():
        rows.extend(external('installed',key,obj))
        for label,q in PARTS.items():
            if label=='service_guard':
                continue
            g=gap(bounds(obj),bounds(q))
            if g<=2.001:
                rows.append(record('installed','internal',key,obj,label,q,g))
    for (k,c),(m,p) in itertools.combinations(mated.items(),2):
        rows.append(record('installed','internal',k,c,m,p,gap(bounds(c),bounds(p))))
    # Conservative union bound over the entire 20 mm axial stroke. Split the
    # first arc below Z375 from the upright tail so the upper frame is respected.
    travel={'plug':box(30,72,316.5,104,90,355.5),
            'arc':box(84,73.25,333.25,142.75,86.75,374.75),
            'tails':box(117.25,73.25,372,142.75,86.75,418)}
    for label,obj in travel.items():
        rows.extend(external('travel',label,obj))
        for key,s in PARTS.items():
            if key=='service_guard':
                continue
            g=gap(bounds(obj),bounds(s))
            if g<=2.001:
                rows.append(record('travel','internal',label,obj,key,s,g))
    # Negative control. A 15 mm forward shift consumes the cable reserve.
    for y in (76,84):
        q=mated['return_'+str(y)].translate((35,0,0))
        rows.extend(external('forward20','tail_'+str(y),q))
    # Moving a left-side exit sufficiently far ahead of the design datum conflicts
    # with the aft post. No port reach credit for an undocumented OEM exit.
    for dx in (20,40):
        q=cable(-81+dx,36.83,331,-24+dx,5.5)
        p=PARTS['post_aft_L']
        rows.append(record('exit_study','internal','shift_'+str(dx),q,'post_aft_L',
                           p,gap(bounds(q),bounds(p))))
    # Larger pack substitutions retain the same lead path for this sensitivity only.
    for name,obj in [('lfp',box(-63,-71,235,133,71,382)),
                     ('nmc40',box(-147,-42.5,235,163,42.5,375))]:
        rows.extend(external('alternate',name,obj))
        for key,s in PARTS.items():
            if 'tail' in key:
                rows.append(record('alternate','cable',name,obj,key,s,gap(bounds(obj),bounds(s))))
    return rows


def write(path,fields,records):
    with path.open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(fields.split())
        w.writerows(records)


def run():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    parser=argparse.ArgumentParser()
    parser.add_argument('output',type=Path)
    parser.add_argument('--step',action='store_true',help='Export the study gauges only')
    args=parser.parse_args()
    out=args.output
    if out.resolve().is_relative_to(ROOT) or out.exists():
        raise ValueError('Use a fresh output directory outside the worktree')
    out.mkdir(parents=True)
    layout()
    source()
    rows=compare()
    write(out/'clearance.csv','case group gauge other box_gap_mm common_mm3 distance_mm',rows)
    write(out/'parts.csv','id bounds_mm nominal_mm3 assumed_g_cm3 model_g',[
        (k,' '.join(f'{x:.4f}' for x in bounds(s)),round(s.Volume(),5),DENSITY[k],
         round(DENSITY[k]*s.Volume()/1000,5) if DENSITY[k] else 'allowance')
        for k,s in PARTS.items()])
    for state in sorted({r[0] for r in rows}):
        bad=[r for r in rows if r[0]==state and r[5]>1e-5]
        print(state,len(bad),[r[2:4] for r in bad][:12],flush=True)
    assert all(r[5]<1e-5 for r in rows if r[0] in ('park','skin_off','window','installed','travel'))
    assert sum(1 for r in rows if r[0]=='forward20' and r[5]>0)==2
    assert len({r[2] for r in rows if r[0]=='vertical' and r[5]>0})==4
    assert len({r[2] for r in rows if r[0]=='closed_skin' and r[5]>0})==4
    assert len({r[2] for r in rows if r[0]=='blank' and r[5]>0})==2
    assert [r[2] for r in rows if r[0]=='charge_only' and r[5]>0]==['service']
    charge=[r for r in rows if r[0]=='charge_only' and r[2]=='charge']
    assert len(charge)==1 and abs(charge[0][6]-3)<1e-5
    assert [r[2] for r in rows if r[0]=='exit_study' and r[5]>0]==['shift_40']
    assert len(rows)==150
    if args.step:
        a=cq.Assembly(name='Fixed31')
        for k,s in PARTS.items():
            a.add(s,name=k)
        a.export(str(out/'Fixed31.step'))
        loaded=cq.importers.importStep(str(out/'Fixed31.step')).solids().vals()
        assert len(loaded)==len(PARTS) and all(s.isValid() for s in loaded)
        assert abs(sum(q.Volume() for q in loaded)-sum(s.Volume() for s in PARTS.values()))<.01
    print('Review geometry only.',len(PARTS),'gauge solids,',len(rows),'nearby pairs')


if __name__=='__main__':
    run()
