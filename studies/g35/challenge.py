"""Additional service and staged survey comparisons. All thresholds conditional."""
from bay import *
from loads35 import read, record
from math import sqrt


def regular(p,n,l,v):
    def w(u):
        return 2*u/(1+sqrt(1-4*.125*u/25.6**2))
    incoming=2*p/(1+sqrt(1-4*.1*p/23.37**2))
    travel=210*n+120*l+180*v+480
    waiting=60*n+120*l+600
    arm=60*(n+v)+40*l
    overhead=2*(n+v+l)*10*150
    return (w(116+incoming/.89)*travel+w(116)*waiting+w(233.888589)*arm+overhead)/3600


def run(src,out):
    from cassette import build
    from loads35 import energy
    out.mkdir(exist_ok=False,parents=True)
    tables=[]
    for r in read(src/"mission.csv"):
        if r["kind"]!="cassette":continue
        d=float(r["scaled_W"])
        one,two=regular(d,12,1,2),regular(d,12,2,1)
        values=[]
        for n in range(9,16):
            for v in range(7):
                first,last=energy(d,n,1,v),energy(d,24-n,2,6-v)
                values.append(max(first,last))
        tables.append(dict(case=r["case"],margin_hardware_kg=r["margin_hardware_kg"],
                    normal_first=one,normal_last=two,normal_margin=432-max(one,two),
                    delayed_best_margin=432-min(values),
                    delayed_upper_six=energy(d,8,2,6),six_margin=432-energy(d,8,2,6)))
    assert abs(regular(85,12,1,2)-335.02)<.01 and abs(regular(85,12,2,1)-333.91)<.01
    assert abs(energy(85,12,1,3)+energy(85,12,2,3)-869.38567)<.001
    record(out,"two_start",tables)
    for k in ["normal_first","normal_last","normal_margin","delayed_best_margin","six_margin"]:
        print(k,min(r[k]for r in tables),max(r[k]for r in tables),flush=True)
    p=load()
    base={r["id"]:p[r["id"]] for r in data if r["module"]!="03-battery"}
    assert len(base)==1989
    rows=[]
    def run_probe(case,objects,q):
        raw=set(objects)&set(bounds)
        s=Scene(objects,bounds,raw)
        hits=s.hits(q)
        b=extent(q)
        closest=12.
        label="cap"
        for i,n in enumerate(s.names):
            y=s.bb[i]
            gap=max(max(b[:3]-y[3:]),max(y[:3]-b[3:]))
            if gap>=closest:continue
            d=q.distance(objects[n])
            if d<closest:
                closest=d
                label=n
        rows.append(dict(case=case,kept=len(objects),closest=label,distance_capped_12_mm=closest,
                         hits=len(hits),conflicts=" ".join(sorted(hits))))
    for label,lo,hi in [("narrow",[-115,-59,235],[131,59,399]),("wing",[-84,59,270],[137,100,359])]:
        for d in [0,2]:
            for advance in [0,500]:
                fixed={k:v for k,v in base.items()if not advance or k!="T8_L1_leaf"}
                g=box(np.array(lo)-d,np.array(hi)+[advance+d,d,d])
                run_probe(f"{label}_{d}_{advance}",fixed,g)
    # The G35 longitudinally supported A30 concept uses a different orientation.
    # Overlay its full soft-pack gauge in the narrow carrier to expose the mismatch.
    q,_=build()
    b=extent(q["A30"])
    assert b[4]>59 and b[1]<-59
    probe=box((-115,-94,249),(635,94,335))
    run_probe("wide_without_changes", {k:v for k,v in base.items() if k!="T8_L1_leaf"},probe)
    record(out,"narrow",rows)
    print(rows,flush=True)


if __name__=="__main__":
    run(Path(sys.argv[1]),Path(sys.argv[2]))
