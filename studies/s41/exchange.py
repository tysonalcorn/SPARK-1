"""Round-trip actual STEP from the shipped containers, not just binary boundary reps."""
from tower import *
report=[]
for item,count in [('tower',348),('bed',129),('alternate-port',1)]:
    records=read(D/(item+'.csv'))
    p=readin(D/(item+'.csv'),D/(item+'.zip'))
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'assembly.step'
        path.write_bytes(zipfile.ZipFile(D/(item+'.zip')).read(path.name))
        ss=cq.importers.importStep(str(path)).val().Solids()
        assert len(ss)==len(records)==count
        for s,r in zip(ss,records):
            v=p[r['id']]
            d=max(abs(bb(v)-bb(s)))
            dv=abs(v.Volume()-s.Volume())
            assert d<.01 and dv<.1 and s.isValid() and v.isValid(),(r,d,dv)
            report.append(dict(model=item,id=r['id'],delta_bounds_mm=round(d,7),delta_volume_mm3=round(dv,7),valid=1,release=0))
        print(item,count,'valid',flush=True)
save('exchange',report)
