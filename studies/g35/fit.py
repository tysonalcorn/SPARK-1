"""S33 interface supplement. Digital clearances only, no loaded release."""
from bay import *


def cage(a):
    # Alternative seated openings for the 2 mm per face EE comparison.
    mod={}
    for side,s in [("L",1),("R",-1)]:
        def b(x0,x1,y0,y1,z0,z1):
            return box((x0,min(y0*s,y1*s),z0),(x1,max(y0*s,y1*s),z1))
        kn="runner_"+side
        g="gate_"+side
        # Preserve anchorage. Shift heel rearward and front lip forward.
        rail=a[kn]
        old=rail.intersect(b(-130,-118.5,46,66,239,284))
        extra=b(-125.5,-122,48,64,228,239)
        base=rail.cut(b(-131,-117,46,66,239,284))
        mod[kn]=single(base.fuse(extra,old.translate((-2.5,0,0))).clean())
        # Leave original M5 and both piloting pins. Keep 4 mm lip thickness.
        q=a[g]
        tip=q.intersect(b(138,145,46,73,245,285))
        stem=q.cut(b(138,145,46,73,245,285))
        mod[g]=single(stem.fuse(b(142,145,48,72,241,245),tip.translate((2,0,0))).clean())
        j="arch_"+str(s)
        x=s*28
        mod[j]=single(a[j].cut(box((x-11,-103,246),(x+11,103,397))).clean())
        pad=box((x-10,-103,246),(x+10,103,397))
        mod["liner_"+str(s)]=single(pad.cut(box((x-11,-101.75,248),(x+11,101.75,395.25))))
    return mod


def mock(g,distance=0,zshift=0):
    return box((-117-g,-99.06-g,250-g+zshift),(137+g+distance,99.06+g,392.24+g+zshift))


def driver(k,a):
    q=a[k]
    b=extent(q)
    y,z=(b[1:3]+b[4:])/2
    rr,extra=(1.5,1.) if k.endswith("M3") else (2.5,1.8)
    # Short entry in the gauge socket plus an unmodeled hand beyond the stem.
    return cq.Solid.makeCylinder(rr,130,(b[3]-extra,y,z),(1,0,0))


def run(src,out):
    out.mkdir(exist_ok=False,parents=True)
    ref=load()
    sf,rows=input_data(src)
    early,front,nom=assemble(ref,sf)
    mods=front|cage(nom)
    final=nom|mods
    print("S33 and G35",len(early),len(final),flush=True)
    changes=[]
    def scene(d,omit=()):
        remain={k:v for k,v in d.items() if k.removeprefix("trim_")not in omit}
        return Scene(remain,bounds,set(remain)-set(mods)-set(sf))
    def test(s,group,k,q,ex=None):
        hits=s.hits(q,ex)
        tests.append(dict(group=group,name=k,checked=len(s.parts)-int(ex in s.parts),hits=len(hits),
                          total_overlap_mm3=round(sum(hits.values()),6),
                          colliders=" ".join(sorted(hits)),release=0))
        if hits:
            print(group,k,hits,flush=True)
        return hits
    tests=[]
    sc=scene(final)
    for k,q in mods.items():
        assert not test(sc,"installed",k,q,k)
        prev="trim_"+k if "trim_"+k in early else k
        density=1.26 if k.startswith("T8")else 7.85 if k.startswith("T9")else 1.1 if k.startswith("liner")else 2.81
        v=q.Volume(1.e-7)
        changes.append(dict(part=k,s33=prev,density_g_cm3=density,
                            volume_mm3=round(v,5),mass_g=round(v*density/1000,5),
                            delta_g=round((v-early[prev].Volume(1.e-7))*density/1000,5),
                            bb_mm=" ".join(f"{x:.4f}"for x in extent(q)),release=0))
    save(out/"changes.csv",changes)
    print("change grams",sum(r["delta_g"]for r in changes),flush=True)
    gates=["gate_L","gate_R","gatebolt_L","gatebolt_R"]
    excluded=set(LEAF+gates+["A60_case"])
    for name,b in [("S33",early),("offset_only",nom),("bay",final)]:
        ss=scene(b,excluded)
        seat=scene(b,["A60_case"])
        for g in (0,2,2.2):
            q=mock(g)
            x=test(seat,name+" seat",str(g),q)
            hit=test(ss,name+" axial",str(g),mock(g,520))
            if name=="S33" and g==0:
                assert set(hit)=={"trim_"+k for k in ST}
            if name=="bay" and g==2:
                assert not x and not hit
    # Reserve for removable, insulated connector module. No cable proof.
    reserve=box((146,-93,245),(200,93,389))
    assert not test(sc,"clearance","front reserve",reserve)
    assert not test(scene(final,LEAF),"clearance","reserve exit",box((146,-93,245),(400,93,389)))
    for k in LEAF:
        if k.endswith("_M3"):
            assert not test(sc,"leaf tool",k,driver(k,final),k)
    openface=scene(final,LEAF)
    for k in gates:
        if k.startswith("gatebolt_"):
            assert not test(openface,"gate tool",k,driver(k,final),k)
    # Cover with captive screws, heads and clips translating as one.
    # Group landing and first departure samples only. Intentionally include
    # cover fastener shanks still aligned with the tapped root.
    for delta in [0.1,2,4,6,8,20,30,42,51,60,80,140]:
        for k in LEAF:
            h=test(openface,"cover draw "+str(delta),k,final[k].translate((delta,0,0)))
    off=scene(final,LEAF+gates)
    for k in ["gate_L","gate_R"]:
        b=extent(final[k])
        assert not test(off,"gate foot",k,box((136,b[1],228),(330,b[4],245)))
        assert not test(off,"gate lip",k,box((141,b[1],245),(330,b[4],282)))
    save(out/"access.csv",tests)
    views={"cover":front,"bay":{k:final[k]for k in list(mods)+["A60_case"]+gates[2:]+["gate_L","gate_R"]},
           "envelopes":{"pack_full":mock(2),"removable_front":reserve}}
    write_views(out,"inspection",views)


if __name__=="__main__":
    if len(sys.argv)!=3:
        raise SystemExit("Supply S33 results and a new output folder")
    run(Path(sys.argv[1]),Path(sys.argv[2]))
