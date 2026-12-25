"""Check saved digital evidence only. No service, motion or release."""
from core35 import *


def review(d):
    def rows(tag):
        return list(csv.DictReader((d/(tag+".csv")).read_text().splitlines()))
    for name,n in [("inspection",39),("cassette",148)]:
        with zipfile.ZipFile(d/(name+".zip")) as z:
            assert z.testzip()is None and z.read(name+".csv")== (d/(name+".csv")).read_bytes()
            reg=rows(name)
            assert len(reg)==n
            for view in {r["view"] for r in reg}:
                assert b"ISO-10303-21" in z.read(view+".step")[:60]
                body=cq.Shape.importBrep(io.BytesIO(z.read(view+".brep"))).Solids()
                records=[r for r in reg if r["view"]==view]
                for j,(q,r)in enumerate(zip(body,records,strict=True),1):
                    assert j==int(r["index"]) and q.isValid()
                    assert abs(q.Volume(1e-7)-float(r["volume"]))<.001
                    assert max(abs(extent(q)-np.fromstring(r["bounds"],sep=" ")))<.001
            print(name,n,"ordered inspection records")
    assert len(rows("transfer"))==93 and not any(float(r["mm3"])for r in rows("transfer"))
    assert len(rows("access"))==159
    assert all(r["hits"]=="0"for r in rows("access")if r["group"].startswith(("cover draw","installed","gate","leaf tool")))
    assert len(rows("mission"))==96 and min(float(r["scaled_W"])for r in rows("mission"))>85
    assert sum(float(r["one_margin_Wh"])>=0 for r in rows("mission"))==16
    assert len(rows("contact"))==5184
    assert len(rows("two_start"))==48 and all(float(r["delayed_best_margin"])<0 for r in rows("two_start"))
    assert len(rows("support"))==4060
    assert sum(int(r["unsupported"])for r in rows("support")if r["lost"]=="bed")==777
    assert sum(int(r["unsupported"])for r in rows("support")if r["lost"]=="rear")==2
    for tag in ["narrow","changes","access","demand","transfer","mission","contact","support","two_start"]:
        assert all(r["release"]=="0"for r in rows(tag))
    print("Digital comparisons reproduced from saved records. All holds remain.")


if __name__=="__main__":
    review(HERE/"results")
