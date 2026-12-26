# SPDX-License-Identifier: MIT
"""Compare the S44 intermediate order with the two independently pinned peer packages."""
from crown import *
def run():
    z=archive(content('L22'))
    src0=archive(archive(content('L21-review')).read('integration.zip'))
    change=archive(z.read('s44-preview.zip'))
    removed={r['id']for r in read(z.read('s44-retire.csv'))}
    A=src0.read('order.txt').decode().splitlines()
    B=change.read('order.txt').decode().splitlines()
    C=archive(get(src,'S44-body.zip'))
    target=C.read('order.txt').decode().splitlines()
    regen=[k for k in A if k not in removed]+B
    assert len(regen)==len(target)==1975 and set(target)==set(regen)
    for bucket in [src0,change,C]:
        print(sha256(bucket.read('assembly.brep')).hexdigest(),flush=True)
    print('identical order',regen==target,flush=True)
    def mapping(bucket):
        return dict(zip(bucket.read('order.txt').decode().splitlines(),cq.Shape.importBrep(io.BytesIO(bucket.read('assembly.brep'))).Solids(),strict=True))
    pool=mapping(src0)|mapping(change);fixed=mapping(C)
    rows=[]
    for k in target:
        m=pool[k]
        n=fixed[k]
        rows.append(dict(id=k,mm3=abs(m.Volume()-n.Volume()),bounds=max(abs(x-y)for x,y in zip(dims(m),dims(n)))))
    print('maximum volume and bounds differences',max(r['mm3'] for r in rows),max(r['bounds']for r in rows))
    save('input_comparison',rows)
    replacement=mapping(archive(z.read('joint.zip')))
    diff={r['id']for r in rows if r['mm3']>.001 or r['bounds']>.0001}
    assert diff=={'cowl_-1','cowl_1'}
    for k in diff:
        pool[k]=replacement[k]
    corrected=[]
    for k in target:
        m=pool[k];n=fixed[k]
        corrected.append(dict(id=k,volume=abs(m.Volume()-n.Volume()),extent=max(abs(x-y)for x,y in zip(dims(m),dims(n)))))
    assert max(r['volume']for r in corrected)<.001 and max(r['extent']for r in corrected)<.0001
    print('all corrected intermediate dimensions agree')
    save('input_corrected',corrected)
if __name__=='__main__':run()
