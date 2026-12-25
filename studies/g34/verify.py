"""Audit saved digital outputs. This does not repeat the CAD motion model."""
import sys
from collections import Counter
from model import HERE,csv,io,zipfile,cq,extent,np


def audit(d,guard):
    def rows(key):
        return list(csv.DictReader((d/(key+".csv")).read_text().splitlines()))
    counts={"stow":86,"manual":80,"lever":135,"partial":37,"partial_pairs":170,
            "pairs":188,"contact":4,"reach":296,"strip":18,"bar":46,"portal":40,
            "timing":6,"route":7,"reactions":576,"split":3}
    if guard:
        counts["travel"]=19
    for k,n in counts.items():
        assert len(rows(k))==n,(k,n)
    assert sum(r["test"]=="omit"for r in rows("stow"))==46
    assert all(float(r["volume_mm3"])==0 for r in rows("lever"))
    assert sum(r["result"]=="impossible" for r in rows("strip"))==14
    assert all(abs(float(r["extra_lower_mm"])-74.31124)<1e-4
               for r in rows("strip")if r["angle"]=="90")
    for k in ["pairs","partial_pairs"]:
        assert sum(float(r["lower_mm"])==0 for r in rows(k))==78
        assert all(float(r["lower_mm"])>=0 for r in rows(k))
    assert min(float(r["leaf_clear_lower_mm"])for r in rows("partial"))>23.15
    assert min(float(r["wall_gap"])for r in rows("reach"))>=8.999
    assert all(r["disposition"]=="NO RELEASE" for r in rows("route"))
    react=rows("reactions")
    assert all(r["disposition"]=="HOLD" for r in react)
    assert sum(5-int(r["feasible_of_5"])for r in react)==1429
    assert sum(float(r["tip_worst_Nm"])<0 for r in react)==24
    totals={"doors":38,"controls":285,"grip":16}
    if guard:
        totals["guards"]=28
        t=rows("travel")
        assert [float(r["overlap_mm3"])for r in t if r["closed_guard"]=="True"]==[5460,8372]
        for key,port,nominal in [("extract","charge",3),("extract","service",6),
                                 ("plug","charge",0),("plug","service",4),("compact","charge",3)]:
            rr=[r for r in t if r["test"]==key and r["port"]==port
                and r["closed_guard"]==r["skins_on"]=="False" and not float(r["grow_each_side_mm"])]
            assert len(rr)==1 and float(rr[0]["gap_mm"])==nominal
    for k,n in totals.items():
        reg=rows(k)
        assert len(reg)==n
        with zipfile.ZipFile(d/(k+".zip"))as z:
            assert z.testzip() is None and z.read(k+".csv")== (d/(k+".csv")).read_bytes()
            views=Counter(r["view"]for r in reg)
            assert set(z.namelist())=={k+".csv"}|{v+e for v in views for e in [".brep",".step"]}
            for v in views:
                assert b"ISO-10303-21" in z.read(v+".step")[:80]
                bodies=cq.Shape.importBrep(io.BytesIO(z.read(v+".brep"))).Solids()
                for i,(b,r) in enumerate(zip(bodies,[x for x in reg if x["view"]==v],strict=True),1):
                    assert int(r["index"])==i and b.isValid()
                    assert abs(b.Volume(1.e-7)-float(r["volume"]))<.001
                    assert max(abs(extent(b)-np.fromstring(r["bounds"],sep=" ")))<.001
        print(k,n,"original review records")
    print("Digital evidence checked. Retain all restrictions.")


if __name__=="__main__":
    from pathlib import Path
    if len(sys.argv)==1:
        audit(HERE/"results",True)
    elif len(sys.argv)==2:
        audit(Path(sys.argv[1]),False)
    else:
        raise SystemExit("Use no argument for the complete saved set or specify the main replay directory")
