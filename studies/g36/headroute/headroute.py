"""Offline assembly cross-check, mm. Requires CadQuery 2.7.0 and assertions."""
from pathlib import Path
import argparse
import sys
import csv
import hashlib
import zipfile
import io
from collections import defaultdict

import numpy as np
import cadquery as cq

parser = argparse.ArgumentParser(description=__doc__)
for arg in ("project", "s33", "head", "output"):
    parser.add_argument(arg, type=Path)
args = parser.parse_args()
if not __debug__:
    raise RuntimeError("Keep assertions enabled")
g = args.project / "studies/g35"
sources = []
def checked(root, names, label):
    for name in names:
        path = root / name
        sources.append(dict(file=label + "/" + name, sha256=hashlib.sha256(path.read_bytes()).hexdigest()))

checked(args.project, ["cad/assembly.zip","cad/parts.csv","studies/g35/core35.py","studies/g35/views35.py",
                       "studies/g35/bay.py","studies/g35/results/carrier.csv","studies/g35/results/cassette.zip"],"project")
checked(args.s33, ["Frame.zip","parts.csv"],"s33")
checked(args.head, ["l8/native/C7B.zip","l8/native/members.csv","l9/cad/N9.zip","l9/cad/register.csv",
                    "l10/design/L10.zip","l10/design/change.csv","l10/neck/K10.zip","l10/neck/register.csv"],"head")
reference = Path(__file__).with_name("sources.csv")
if reference.is_file():
    assert sources == list(csv.DictReader(reference.read_text().splitlines())), "input revision changed"
sys.path.insert(0, str(g.resolve()))
from bay import LEAF, load, data, assemble, input_data, save, collision, extent, box

def solids(z, name):
    return cq.Shape.importBrep(io.BytesIO(z.read(name+".brep"))).Solids()

def layer(folder, name, ledger, key="parts"):
    rows = list(csv.DictReader((args.head/folder/ledger).read_text().splitlines()))
    with zipfile.ZipFile(args.head/folder/name) as z:
        ids = z.read(key+".txt").decode().splitlines()
        assert ids == [r["id"] for r in rows] and len(ids) == len(set(ids))
        return dict(zip(ids, solids(z,key), strict=True)), {r["replaces"] for r in rows if r.get("replaces")}

def view(z,name):
    rows = [r for r in csv.DictReader(z.read("cassette.csv").decode().splitlines()) if r["view"]==name]
    parts = {}
    for i,(r,q) in enumerate(zip(rows,solids(z,name),strict=True),1):
        assert int(r["index"])==i and np.max(abs(extent(q)-np.fromstring(r["bounds"],sep=" "))) < .00011
        parts[r["id"]]=q
    assert len(parts)==len(rows)
    return parts

def without(p,omit):
    assert set(omit) <= p.keys(), set(omit)-p.keys()
    return {k:q for k,q in p.items() if k not in omit}

p = load()
frame,_ = input_data(args.s33)
_,front,base = assemble(p,frame)
with zipfile.ZipFile(g/"results/cassette.zip") as z:
    seat, pinned, out = [view(z,n) for n in ("seated","pinned","transferred")]
base = without(base,{"A60_case"}) | seat
for directory,name,ledger,key in [("l8/native","C7B.zip","members.csv","installed"),
                                  ("l9/cad","N9.zip","register.csv","parts"),
                                  ("l10/neck","K10.zip","register.csv","parts"),
                                  ("l10/design","L10.zip","change.csv","parts")]:
    new,old = layer(directory,name,ledger,key)
    if directory=="l8/native":
        old = {r["id"] for r in data if r["revision"]=="L3"}
    if directory=="l10/design":
        old.update(("IO14_S_camheadL","IO14_S_camheadR"))
        sensor = new
    if directory=="l10/neck":
        neck = new
    base = without(base,old)
    assert not new.keys() & base.keys()
    base.update(new)
    print(directory,len(base),flush=True)
tray = {r["id"]:base[r["id"]] for r in data if r["module"]=="05-tray" and r["id"] in base}
changes = sensor | neck
scope = defaultdict(dict)
for row in csv.DictReader((g/"results/carrier.csv").read_text().splitlines()):
    k = row["id"]
    scope[row["scope"]][k] = pinned[k]
assert len(scope["swap"]) == 31
openface = without(base,LEAF)
docked = openface | scope["shop"]
gates = ["gate_L","gate_R","gatebolt_L","gatebolt_R","stop_front_1","stop_front_-1"]
movers = scope["swap"] | without(scope["shop"],["support"])
remain = without(docked,list(movers)+gates)
assert out.keys() == movers.keys() | {"support"}
for k,q in movers.items():
    assert np.max(abs(extent(q.translate((405,0,0))) - extent(out[k]))) < .0001

# Exact common volumes on pairs surviving conservative bounds.
cache = {}
def bounds(q):
    if q not in cache:
        cache[q] = extent(q)
    return cache[q]

def envelope(q,dx):
    b = bounds(q)
    return box(b[:3], b[3:]+(dx,0,0))

summary,details = [],[]
def screen(stage, probes, target, nearest=True):
    names = list(target)
    B = np.stack([bounds(target[k]) for k in names])
    hits=[]; best=(float("inf"),"","")
    tests=0
    for k,q in probes.items():
        a = bounds(q)
        overlap = np.minimum(a[3:],B[:,3:])-np.maximum(a[:3],B[:, :3])
        for idx in np.flatnonzero(np.min(overlap,axis=1)>1e-6):
            n = names[idx]
            if n==k:
                continue
            tests+=1
            v = collision(q,target[n])
            if v>1.e-5:
                hits.append((k,n,v))
                details.append(dict(stage=stage,probe=k,part=n,common_mm3=round(v,6)))
        if nearest:
            lower = np.linalg.norm(np.minimum(overlap,0.),axis=1)
            for idx in np.argsort(lower):
                if lower[idx] >= best[0] - 1.e-6:
                    break
                n=names[idx]
                if n != k:
                    best=min(best,(q.distance(target[n]),k,n))
    r=dict(stage=stage,probes=len(probes),targets=len(target),booleans=tests,intersections=len(hits),
           gap_mm=round(best[0],5) if nearest else "",probe=best[1],part=best[2],release=0)
    print(r,flush=True)
    summary.append(r)

frame_live = {k:base[k] for k in frame if k in base and k not in scope["fixed"]}
reserve={"inner":box((45,-44,200),(275,44,248)),"outer":box((275,-44,140),(920,44,248))}
dock={"body":box((310,-123,0),(650,123,365))}
screen("lower reserve except landing",reserve,without(docked,["support"]))
screen("lower reserve to sensors",reserve,changes)
screen("lower reserve to S33",reserve,frame_live)
screen("dock reserve to exposed vehicle",dock,openface)
screen("dock reserve to S33",dock,frame_live)
screen("dock reserve to sensor and neck",dock,changes)
screen("dock reserve to tray",dock,tray)

revised={"inner":box((85,-44,200),(275,44,248)),"outer":reserve["outer"]}
screen("stepped reserve except landing",revised,without(docked,["support"]))
screen("stepped reserve to S33",revised,frame_live)
screen("sensor and neck to retained body",changes,without(base,changes),False)
screen("sensor and neck to retained S33",changes,frame_live)
screen("sensor and neck to empty tray",changes,tray)
screen("sensor and neck to seated G35",changes,seat)
screen("seated G35 to entire assembly",seat,base,False)
cover = {k:envelope(base[k],140) for k in LEAF}
screen("cover 140 bound to sensor and neck",cover,changes)
screen("cover 140 bound to tray",cover,tray)
screen("cover 140 bound to prospective dock",cover,dock)
screen("cover 12 offsets to retained body",{f"{k}_{d}":base[k].translate((d,0,0)) for k in LEAF
        for d in (.1,2,4,6,8,20,30,42,51,60,80,140)},openface,False)
screen("shop handoff to entire assembly",scope["shop"],docked,False)
screen("support approach",{"dock":box((45,-44,228),(650,44,249))},openface,False)
draw={k:envelope(q,405) for k,q in movers.items()}
screen("draw 405 bound to retained body",draw,remain,False)
screen("draw 405 bound to sensor and neck",draw,changes)
screen("draw 405 bound to tray",draw,tray)
screen("draw 405 bound to S33",draw,{k:remain[k] for k in frame_live if k in remain})
screen("transfer end to sensor and neck",out,changes)
screen("transfer end to retained body",without(out,["support"]),remain,False)
screen("lower reserve to moving bound",reserve,draw)
# Reproduce old plenum and vertical counterexample for comparison.
screen("legacy front plenum",{"plenum":box((-115,-60,223),(637,102,403))},changes)
screen("vertical pack envelope",{"A30 vertical":box((-108.11,-77.47,255),(128.11,77.47,780))},changes)
def C(p,axis,r,h):
    return cq.Solid.makeCylinder(r,h,p,axis)

tools={}
for y,z,dy,dz in [(45,370,17.55,7.95),(-45,370,10,5)]:
    tools["boot_"+str(y)]=box((114,y-dy-3,z-dz-3),(325,y+dy+3,z+dz+3))
screen("isolated plug plus 3", tools,without(docked,["face_1","face_-1"]),False)
screen("plug bound to sensor and neck", tools,changes)
screen("plug bound to dock",tools,dock)
for y in [-60,60]:
    k="gatebolt_"+("L" if y>0 else "R")
    screen("gate bit "+k,{k:C((142.6,y,233.5),(1,0,0),3,155)},docked,False)
screen("gate removal",{str(y):box((136,y-12,228),(304,y+12,282)) for y in (-60,60)},remain,False)
screen("keeper access",{"stem":C((157,-90,283),(0,1,0),1.5,102),"driver":C((157,-90,283),(0,1,0),3,85.5),
        "socket":C((157,4.5,283),(0,1,0),4.25,85.5)},without(docked,["keeper","keeper_nut"]),False)
screen("pin entry",{"stem":C((157,0,276),(0,0,1),4,110),"head":C((157,0,320),(0,0,1),7,70)},
       without(docked,["pin","keeper","keeper_nut"]),False)
bits={}
for k in LEAF:
    if k.endswith("_M3"):
        b=bounds(base[k])
        bits[k]=C((b[3]-1,(b[1]+b[4])/2,(b[2]+b[5])/2),(1,0,0),1.5,130)
screen("panel tool",bits,base,False)
# Isolate the swept service lane from the later landing.
safe={"inner":box((85,-44,204),(275,44,245)),"outer":box((275,-44,140),(920,44,245))}
screen("raised step to pinned body except landing",safe,without(docked,["support"]))
screen("raised step to draw",safe,draw)
screen("raised step axial approach",{"tongue":box((85,-44,204),(920,44,245)),"outer":safe["outer"]},openface)
screen("cover 140 through 520 withdrawal",{k:envelope(base[k].translate((140,0,0)),380) for k in LEAF},openface)
screen("cover at 140 to dock",{k:base[k].translate((140,0,0)) for k in LEAF},dock)
screen("cover at 520 to dock",{k:base[k].translate((520,0,0)) for k in LEAF},dock)
screen("isolate plugs before docking",tools,without(openface,["face_1","face_-1"]),False)
screen("panel tool to dock",bits,dock)
screen("gate removal to dock",{str(y):box((136,y-12,228),(304,y+12,282)) for y in (-60,60)},dock)
assert len(base)==2131 and len(tray)==135 and len(changes)==65 and len(movers)==35

# Overlay the revised runner, liner, arch, fixture and independent catches.
here=Path(__file__).resolve().parent.parent/'results'
with zipfile.ZipFile(here/'station.zip')as z:
    def variant(label):
        rows=[r for r in csv.DictReader(z.read('station.csv').decode().splitlines())if r['view']==label]
        return dict(zip([r['id']for r in rows],solids(z,label),strict=True))
    at=variant('at_dock')
    final=variant('captured')
    emergency=variant('core_loss')
hw=list(csv.DictReader((here/'hardware.csv').read_text().splitlines()))
replacement={r['id']:at[r['id']] for r in hw if r['scope']=='vehicle'}
deck={r['id']:at[r['id']]for r in hw if r['scope']not in ['vehicle','park']}
fleet=base|replacement
ready=without(fleet,LEAF)
stopset=without(ready,gates)
screen('G36 assembled changes',replacement,fleet,False)
screen('G36 docked hardware',deck,ready|movers,False)
screen('G36 dock to tray',deck,tray)
screen('G36 dock to neck and sensors',deck,changes)
for label,group in [('receiver',final),('loss at 185',emergency)]:
    screen('G36 '+label,group,without(stopset,list(movers.keys()&stopset.keys())),False)
# Runner slot is engaged by two 4.4 mm pilot cylinders, with the gate
# face touching x136. A rectangular projection overstates the swept volume.
for sign,n in [(-1,'R'),(1,'L')]:
    y=60*sign
    k='gate_'+n
    arm=at[k]
    blade=box((136,y-12,228),(304,y+12,282))
    cylinders={}
    for yi in (y-8,y+8):
        cylinders[str(yi)]=cq.Solid.makeCylinder(2.2,165,(132,yi,233.5),(1,0,0))
    remainder=arm.cut(blade,*list(cylinders.values()))
    assert sum(abs(s.Volume())for s in remainder.Solids())<1e-5
    contact=box((135,y-7.5,250),(301,y+7.5,281))
    screen('G36 coarse gate '+n,{'comparison':box((135,y-12,228),(304,y+12,282))},stopset|deck,False)
    screen('G36 gate sectors '+n,cylinders|{'blade':blade,'pad':contact},stopset|deck,False)
    screw=cq.Solid.makeCylinder(2.5,177,(121.5,y,233.5),(1,0,0))
    head=cq.Solid.makeCylinder(4.25,165,(137.5,y,233.5),(1,0,0))
    screen('G36 gate screw extraction '+n,{'body':screw,'head':head},without(ready,['gatebolt_'+n])|deck,False)
    for off in [.05,.10,.20,.25,.30]:
        screen('G36 gate pilot drift '+n+' '+str(off),{j:v.translate((0,off,0))for j,v in cylinders.items()},
               {'runner_'+n:stopset['runner_'+n]},False)
# Check actual free lateral space at two critical transfer stations.
for d in (75,185):
    for side,yaw in [(0,0),(.2,.1),(.2,.2),(.2,-.2),(.2,-.3),(-.2,.3)]:
        q=at['floor'].translate((d,side,-.3 if d>154 else 0))
        q=q.rotate((157+d,side,0),(157+d,side,1),yaw)
        screen(f'G36 yaw {d} {side} {yaw}',{'floor':q},
               without(stopset,scope['swap'].keys())|deck,False)
# Retain all sensors and revised service parts while comparing the alternative
# wheel shell. The service path must also clear the new wheel reservations.
def omit(k):
    return k.startswith(('fork','wheelbolt'))or(k.startswith('G25_')and k.split('_')[-1]in
       ['tire','cap','rear','face','pilot','port0','port1'])
compare={k:v for k,v in fleet.items()if not omit(k)}
assert len(fleet)-len(compare)==34
for band,diam,lo,hi in [('tire',120,226.5,261.5),('body',92,137.5,226.5),('tail',92,107.5,137.5)]:
    both={str(s):cq.Solid.makeCylinder(diam/2,hi-lo,(-8,s*lo,60),(0,s,0))for s in (-1,1)}
    screen('G36 MW250 '+band,both,compare)
    screen('G36 MW250 '+band+' to dock',both,deck)
    screen('G36 MW250 '+band+' to extraction',both,{k:envelope(q,405)for k,q in movers.items()})

args.output.mkdir(exist_ok=True,parents=True)
save(args.output/"sources.csv",sources)
save(args.output/"inspection.csv",summary)
if details:
    save(args.output/"overlaps.csv",details)


