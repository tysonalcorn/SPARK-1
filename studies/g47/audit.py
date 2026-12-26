# SPDX-License-Identifier: MIT
"""Round-trip verification of authored STEP and repeat key numerical invariants."""
from loadcase import *
def audit():
    a=[]
    for f in sorted(out.glob('*.step')):
        t=cq.importers.importStep(str(f)).val().Solids()
        expected=data(f.stem)
        err=sum(abs(k.Volume()-float(v['mm3']))for k,v in zip(t,expected,strict=True))
        invalid=sum(not k.isValid()for k in t)
        print(f,err,invalid,flush=True)
        assert invalid==0 and err<1
        a.append(dict(file=f.name,solids=len(t),error=err,invalid=invalid))
    save('roundtrip',a)
    # Independent offset-tool comparison. Keep the exact raised ports.
    x={k:t for k,t in read_gauge('lower').items()if k.endswith('post1') or ('0' in k and k.startswith(('D0','U0')) and not k.endswith(('XT60','SB50')))}
    rows=[]
    for sign,p in [(1,'D'),(-1,'U')]:
        for delta in (-3,0,1,2,3,5,10,11):
            gauge=flip(cub(142+delta,240+delta,277,483,234,302),sign)
            contacts=[]
            compare('dummy',{p:gauge},x,contacts)
            rows.append(dict(side=p,lateral=delta,controlled=f'[{142+delta},{240+delta}]',pairs=len(contacts),
                mm3=sum(j['mm3']for j in contacts),hit=sum(j['hit']for j in contacts),
                leftwall=142+delta-143,rightwall=250.25-240-delta,boot_left=152-142-delta,boot_right=240+delta-231))
    save('service_key',rows)
    screen=[]
    for k in ['beam_fit','skin_fit','fixture_check','sweep_contacts','staged_hits','disconnect','guard_test','revised_fit','alternate_contacts']:
        t=data(k);screen.append(dict(name=k,pairs=len(t),hits=sum(int(r['hit'])for r in t)))
    save('audit',screen)
    assert not any(int(t['hits'])for t in data('staged'))
    assert sum(int(r['hit'])for r in data('sweep_contacts'))==20
    assert len(data('staged'))==128
    assert len(data('authority'))==336
    print('all checks complete')
if __name__=='__main__':audit()
