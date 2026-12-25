"""Rebuild the fixed-core topology, serialize and verify exported geometry."""
from core import *
import tempfile
def emit(z,k,b):
    zi=zipfile.ZipInfo(k,(2026,1,1,0,0,0))
    z.writestr(zi,b,compress_type=zipfile.ZIP_DEFLATED)
rows=[]
for k,q in take.items():
    n,d=hits(q,body,{k},bb)
    rows.append(dict(id=k,broad=len(body)-1,booleans=n,intersections=len(d),volume_mm3=sum(d.values()),detail=str(d)))
save('fit',rows)
assert not any(r['intersections']for r in rows)
with zipfile.ZipFile(out/'Fixed.zip','w') as z:
    for name,bl in [('assembly',body),('module',take)]:
        batch=cq.Compound.makeCompound(list(bl.values()))
        f=io.BytesIO()
        batch.exportBrep(f)
        emit(z,name+'.brep',f.getvalue())
        emit(z,name+'.txt','\n'.join(bl)+'\n')
        if name=='module':
            with tempfile.TemporaryDirectory()as d:
                p=Path(d)/'module.step'
                batch.exportStep(str(p))
                data=re.sub(rb"FILE_NAME\(.*?\);",b"FILE_NAME('S36','',('SPARK-1'),('SPARK-1'),'CadQuery','OCCT','');",p.read_bytes(),count=1,flags=re.S)
                p.write_bytes(data)
                chk=cq.importers.importStep(str(p)).val().Solids()
                assert len(chk)==len(bl)and all(s.isValid()for s in chk)
                emit(z,'module.step',data)
                save('exchange',[dict(id=i,index=j+1,valid=1,mm3=round(vol(s),6),error_mm3=round(abs(vol(s)-vol(bl[i])),7))for j,(i,s)in enumerate(zip(bl,chk))])
final=brep(out/'Fixed.zip','assembly')
assert len(final)==2233 and all(np.max(abs(mm(final[k])-bb[k]))<.01 for k in final)
print('verified assemblies',len(final),len(chk))
