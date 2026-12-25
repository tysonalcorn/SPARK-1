"""EE32 service-clearance comparison, requiring the exact original cassette study."""
from model import *
from exchange import write_views
import sys

EE = "92aa42bc96764125d54562d38f3ab72b23bfb3afcb2352a29f5d7f180148c3d1"
SKINS={"T8_L1_leaf","T8_L1_rear_L","T8_L1_rear_R"}


def run(src,out):
    assert hashlib.sha256(src.read_bytes()).hexdigest()==EE
    c={r["id"]:np.fromstring(r["bounds_mm"],sep=" ") for r in csv.DictReader(src.read_text().splitlines())}
    assert len(c)==25
    parts=load()
    fixed={r["id"]:parts[r["id"]] for r in data if r["module"]!="03-battery"}
    assert len(fixed)==1989 and SKINS<=set(fixed)
    sets={k:box(b[:3],b[3:]) for k,b in c.items()}
    assert not set(fixed)&set(sets)
    all_parts=fixed|sets
    bb=bounds|c
    out.mkdir(parents=True,exist_ok=False)
    rows=[]
    views={}
    for name,x,z,h in [("charge",127,284,18),("service",30,336,25)]:
        key=name+"_guard"
        seat=name+"_housing"
        a=c[key]
        assert a[0]==x and a[3]==x+7 and c[seat][3]==x
        assert a[1]==68 and a[4]==94 and a[2]+a[5]==2*z
        high=a[5]-z
        other="charge_guard" if name=="service" else "service_guard"
        # Other guard remains closed. A disconnected guard parked at X380 would
        # block the subsequent path of any longer grip. It must transfer away.
        def test(label,x1,w,d,closed,skins,grow):
            b=np.array([x,81-w-grow,z-d-grow,x1,81+w+grow,z+d+grow])
            q=box(b[:3],b[3:])
            hits={}
            nearest=(1.e6,"")
            for k,t in all_parts.items():
                if (not closed and k==key) or (not skins and k in SKINS):
                    continue
                y=bb[k]
                gap=np.linalg.norm(np.maximum(0,np.maximum(y[:3]-b[3:],b[:3]-y[3:])))
                if gap>min(nearest[0],12)+1.e-5:
                    continue
                if gap<.00001:
                    v=collision(q,t)
                    if v>1.e-5:
                        hits[k]=round(v,5)
                if k!=seat:
                    nearest=min(nearest,(q.distance(t),k))
            clear=nearest[0]
            assert clear<12
            row=dict(port=name,test=label,closed_guard=closed,skins_on=skins,
                     grow_each_side_mm=grow,nearest_excluding_seat=nearest[1],
                     gap_mm=round(clear,6),overlap_mm3=round(sum(hits.values()),6),
                     conflicts=" ".join(f"{k}={v}" for k,v in sorted(hits.items())))
            rows.append(row)
            if label=="plug" and closed:
                assert hits=={key:5460. if name=="charge" else 8372.}
            if not skins and not grow and not closed:
                assert not hits
                views[name+"_"+label]={seat:sets[seat],other:sets[other],
                    "post_fore_L":sets["post_fore_L"],"separator":sets["separator"],
                    "travel_envelope":q}
                if nearest[1] not in views[name+"_"+label]:
                    views[name+"_"+label][nearest[1]]=all_parts[nearest[1]]
        test("plug",310,21,h,True,False,0.)
        test("extract",387,13,high,False,True,0.)
        for grow in [0.,1.2,3.2]:
            test("extract",387,13,high,False,False,grow)
            test("plug",310,21,h,False,False,grow)
            if name=="charge":
                test("compact",310,18,15,False,False,grow)
    save(out/"travel.csv",rows)
    write_views(out,"guards",views)


if __name__=="__main__":
    if len(sys.argv)!=3:
        raise SystemExit("Supply cassette.csv and a new output directory")
    run(Path(sys.argv[1]),Path(sys.argv[2]))
