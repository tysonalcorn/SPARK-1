# SPDX-License-Identifier: MIT
from model import *
def archive(name,D,step):
    q=cq.Compound.makeCompound(list(D.values()))
    f=io.BytesIO();q.exportBrep(f);data=f.getvalue()
    file=out/(name+'.zip')
    with zipfile.ZipFile(file,'w',zipfile.ZIP_DEFLATED)as z:
        z.writestr('assembly.brep',data);z.writestr('order.txt','\n'.join(D)+'\n')
        if step:
            p=out/(name+'.step')
            q.exportStep(str(p))
            v=cq.importers.importStep(str(p)).val().Solids()
            z.write(p,p.name);p.unlink()
        else:v=cq.Shape.importBrep(io.BytesIO(data)).Solids()
    records=[]
    for (k,a),q in zip(D.items(),v,strict=True):
        mm=abs(q.Volume()-a.Volume());d=(a.Center()-q.Center()).Length
        assert mm<.1 and d<.01 and q.isValid(),(k,mm,d)
        records.append(dict(id=k,owner=G.get(k,meta.get(k,{}).get('lot','L21')),bounds=fmt(bb(a)),mm3=round(a.Volume(),6),volume_change=round(mm,6),shift=round(d,7),release=0))
    outcsv(name+'-index',records);print(name,len(D),file.stat().st_size,flush=True)
assert len(R|N)==1975
archive('S44-change',N,True)
archive('S44-body',R|N,False)

