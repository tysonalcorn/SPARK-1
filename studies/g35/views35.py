"""Store ordered, project-only inspection views with transfer checks."""
from core35 import *
import tempfile
import re


def write_views(out,name,views):
    records=[]
    data={}
    for view,items in views.items():
        print("view",view,len(items),flush=True)
        model=cq.Compound.makeCompound(list(items.values()))
        b=io.BytesIO()
        model.exportBrep(b)
        data[view+".brep"]=b.getvalue()
        brep=cq.Shape.importBrep(io.BytesIO(b.getvalue())).Solids()
        with tempfile.TemporaryDirectory() as tmp:
            f=Path(tmp)/(view+".step")
            model.exportStep(str(f))
            header=("FILE_NAME('"+f.name+"','2026-01-01T00:00:00',('SPARK-1'),"
                    "('SPARK-1'),'Open CASCADE','CadQuery','');")
            step=re.sub(rb"FILE_NAME\(.*?\);",header.encode(),f.read_bytes(),flags=re.S)
            assert header.encode() in step
            data[view+".step"]=step
            f.write_bytes(step)
            reread=cq.importers.importStep(str(f)).val().Solids()
        for i,((k,q),aa,bb) in enumerate(zip(items.items(),brep,reread,strict=True),1):
            v=q.Volume(1.e-7)
            for other in (aa,bb):
                assert other.isValid() and abs(other.Volume(1.e-7)-v)<.01,(view,k)
                assert max(abs(extent(other)-extent(q)))<.002,(view,k)
            records.append(dict(view=view,index=i,id=k,volume=round(v,6),
                                bounds=" ".join(f"{t:.4f}" for t in extent(q))))
    save(out/(name+".csv"),records)
    data[name+".csv"]=(out/(name+".csv")).read_bytes()
    with zipfile.ZipFile(out/(name+".zip"),"w") as z:
        for k,b in data.items():
            z.writestr(zipfile.ZipInfo(k),b,compress_type=zipfile.ZIP_DEFLATED)
    print(name,len(records),flush=True)
