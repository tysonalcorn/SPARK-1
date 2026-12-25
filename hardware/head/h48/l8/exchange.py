"""Write named STEP and re-import against native geometry. No hardware control."""
from review import *
import tempfile,re
def run(out,write=False):
    with zipfile.ZipFile(D/'native/C7B.zip')as z:
        ids=z.read('installed.txt').decode().splitlines()
        native=solids(z,'installed')
    m=rows(D/'native/members.csv')
    assert len(m)==801 and [r['id']for r in m]==ids
    with tempfile.TemporaryDirectory()as tmp:
        f=Path(tmp)/'L8.step'
        if write:
            model=cq.Assembly(name='L8')
            for q,r in zip(native,m,strict=True):
                rgb=[x/255 for x in bytes.fromhex(r['sRGB'])]
                model.add(q,name=r['id'],color=cq.Color(*rgb))
            model.export(str(f),write_pcurves=False)
            with zipfile.ZipFile(out,'w',8)as z:z.writestr(zipfile.ZipInfo('L8.step'),f.read_bytes(),compress_type=8)
        with zipfile.ZipFile(out)as z:
            assert z.namelist()==['L8.step']
            data=z.read('L8.step')
        f.write_bytes(data)
        names=re.findall(rb"= PRODUCT\(\s*'([^']+)'",data)
        assert [s.decode()for s in names[1:]]==ids
        imported=cq.importers.importStep(str(f)).solids().vals()
        print('STEP labels',len(names)-1,'imported',len(imported),flush=True)
        errors=[]
        for key,a,b in zip(ids,native,imported,strict=True):
            assert b.isValid(),key
            delta=float(np.max(abs(bb(a)-bb(b))))
            dv=abs(b.Volume()/a.Volume()-1)
            assert delta<.01 and dv<.001,(key,delta,dv)
            errors.append((delta,dv))
        print('Maximum bound change in mm, maximum relative volume change',np.max(errors,axis=0))
if __name__=='__main__':
    run(Path(sys.argv[1]),'--create'in sys.argv)
