"""G35. Removable lower cover and paired spans for the S33 low bay."""
from core35 import *
from views35 import write_views
import sys

OFF=60.
SIDE=16.
ST=["J24_return"+s+i for s in "LR" for i in "01"]
LEAF=["T8_L1_leaf"]+[r["id"]for r in data if r["id"].startswith("T9_L1_leaf_")]
assert len(LEAF)==9 and len(ST)==4


def input_data(folder):
    reg=folder/"parts.csv"
    cad=folder/"Frame.zip"
    assert hashlib.sha256(reg.read_bytes()).hexdigest()=="3c28ba314d1afddc3d2e7e8c4e0564d4002618f3ec522b16bf25b08a4589e7e2"
    with zipfile.ZipFile(cad) as z:
        bodies=cq.Shape.importBrep(io.BytesIO(z.read("Frame.brep"))).Solids()
    rows=list(csv.DictReader(reg.read_text().splitlines()))
    pieces={}
    for b,r in zip(bodies,rows,strict=True):
        assert np.max(abs(extent(b)-np.fromstring(r["bounds_mm"],sep=" ")))<.0001
        assert b.isValid() and abs(b.Volume()-float(r["volume_mm3"]))<.01
        pieces[r["id"]]=b
    return pieces,rows


def removed(row):
    k=row["id"]
    if k.startswith("C30_receiver_"):
        return False
    if row["module"]=="03-battery":
        return not k.startswith(("B24_nut_","B24_M5x10_"))
    return (k.startswith(("T9_L1_leaf_", "T9_rear_")) and k.endswith(("_bolt","_M3"))
        or k.startswith(("J24_return","J24_rear")) and k.endswith(("L0","R0","R1","L1"))
        or k.startswith(("C30_","K29_","G30_")) or k.startswith("G25_") and ("_M8_" in k or k.endswith("_cartridge")))


def rib(q,s):
    a=extent(q)
    def block(x0,x1,y0,y1):
        return box((x0,min(y0*s,y1*s),a[2]),(x1,max(y0*s,y1*s),a[5]))
    # Keep unmodified heel and distal tapped seat as gauges. Machine one piece.
    root=q.intersect(block(60,96,80,150))
    toe=q.translate((OFF,s*SIDE,0)).intersect(block(a[3]+OFF-8,a[3]+OFF+1,105,115))
    mid=block(92,96,105,111).fuse(block(92,a[3]+OFF-6,105,109))
    return single(root.fuse(mid).fuse(toe).clean())


def apron(q):
    # Separate along mid-plane, move one half each way, fill the gap.
    l=single(q.intersect(box((100,0,200),(200,100,410))))
    r=single(q.intersect(box((100,-100,200),(200,0,410))))
    f,=[f for f in l.Faces() if abs(f.Center().y)<.0001]
    c=cq.Solid.extrudeLinear(f.outerWire(),f.innerWires(),(0,2*SIDE,0))
    result=l.translate((0,SIDE,0)).fuse(r.translate((0,-SIDE,0))).fuse(c.translate((0,-SIDE,0))).clean()
    result=single(result.translate((OFF,0,0)))
    # Return skirts on the inside of the shell. Local relief for each metal tab.
    for s in [-1,1]:
        y=min(116*s,113.5*s)
        profile=[(153,202),(207,202),(209,280),(210,403),(153,403)]
        wall=cq.Workplane("XZ",origin=(0,y,0)).polyline(profile).close().extrude(-2.5).val()
        for z in (259,374):
            wall=wall.cut(box((145,y-1,z-9),(206.8 if z==259 else 208.6,y+4,z+9)))
        result=single(result.fuse(wall).clean())
    for x,z in [(207,202),(210,400.5)]:
        result=single(result.fuse(box((153,-114,z),(x,114,z+2.5))).clean())
    return result


def make(p):
    q={"T8_L1_leaf":apron(p["T8_L1_leaf"])}
    for k in ST:
        q[k]=rib(p[k],1 if "L" in k else -1)
    for k in LEAF[1:]:
        q[k]=p[k].translate((OFF,SIDE if extent(p[k])[1]>0 else -SIDE,0))
    return q


def assemble(p,studied):
    earlier={r["id"]:p[r["id"]]for r in data if not removed(r)}|studied
    mod=make(p)
    replace=["trim_"+k if "trim_"+k in earlier else k for k in mod]
    assert set(replace)<=set(earlier)
    final={k:v for k,v in earlier.items()if k not in replace}|mod
    assert len(earlier)==len(final)
    return earlier,mod,final
