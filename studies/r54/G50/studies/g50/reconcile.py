# SPDX-License-Identifier: MIT
from core import *
from system import back
def update():
    rows=[]
    for name in ['installed','protected']:
        a=home/'input'/('update_'+name)
        l=read(a.with_suffix('.csv').read_bytes())
        q=cq.importers.importStep(str(a.with_suffix('.step'))).val().Solids()
        curr=dict(zip([r['id'] for r in l],q,strict=True))
        orig=read_gauge('ee_'+name)
        assert sorted(orig)==sorted(curr)
        for k in curr:
            q,r=orig[k],curr[k]
            assert r.isValid()
            d=q.Volume()+r.Volume()-2*intersect(q,r)
            rows.append(dict(gauge=k,orig=q.Volume(),current=r.Volume(),different_mm3=d))
            if k!='D_back':assert abs(d)<1e-4,k
        if name=='protected':continue
        plate=curr['D_back']
        curr.update(D_sled=read_gauge('relief')['D_sled'])
        updated=plate.fuse(zc(188,205,214,1.5,9)).clean().cut(cub(158.05,198,197,245,228,305.8),cub(161.05,194,205.5,211,213,226),zc(188,203,214,1.5,9)).clean()
        ref=read_gauge('relief')['D_back']
        d=updated.Volume()+ref.Volume()-2*intersect(updated,ref)
        assert abs(d)<1e-5
        rows.append(dict(gauge='after relief',orig=ref.Volume(),current=updated.Volume(),different_mm3=d))
        alt=read_gauge('ee_installed')
        for dx,dy in product([-2,0,2],repeat=2):
            for z in [0,8,16,20,24,26,28]:
                old=[t.translate((dx,dy,-z))for k,t in alt.items() if k.startswith(('D_feed','D_load'))]
                if z>=16:old.append(cub(161.05+dx,176.95+dx,201.75+dy,238.25+dy,305.65-z,313-z))
                overlap=sum(intersect(t,plate)for t in old if bb(dims(t),dims(plate)))
                rows2.append(dict(dx=dx,dy=dy,stroke=z,hit=int(overlap>1e-5),mm3=overlap))
    save('version',rows);save('revised_back',rows2)
rows2=[]
if __name__=='__main__':update()
