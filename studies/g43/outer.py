# SPDX-License-Identifier: MIT
"""Test both published 48 V heights and an exterior view corridor, with S30 frozen."""
from common import *
def run(src,out):
    import cadquery as cq
    parts=read(get(src,'parts.csv'))
    solids=cq.Shape.importBrep(io.BytesIO(member(src,'assembly.zip','assembly.brep'))).Solids()
    assert len(parts)==len(solids)==2033
    use=[(r,s,list(map(float,r['bounds_mm'].split()))) for r,s in zip(parts,solids) if r['module'] not in ('02-carriers','03-battery')]
    assert len(use)==1921
    results=[]
    def box(half_x,half_y,z1,z2):
        return cq.Solid.makeBox(2*half_x,2*half_y,z2-z1,pnt=(-half_x,-half_y,z1))
    for label,z1,z2 in [('above357',357,365),('outer357',310,357),('outer365',318,365)]:
        inside=label=='above357'
        g=box(232.5,272.5,z1,z2) if inside else box(520,520,z1,z2).cut(box(232.5,272.5,z1-1,z2+1))
        for r,s,b in use:
            if b[5]<=z1 or b[2]>=z2:continue
            if inside and (b[0]>=232.5 or b[1]>=272.5 or b[3]<=-232.5 or b[4]<=-272.5):continue
            if not inside and b[0]>=-232.5 and b[1]>=-272.5 and b[3]<=232.5 and b[4]<=272.5:continue
            c=s.intersect(g)
            v=sum(abs(t.Volume()) for t in c.Solids())
            if v>1.e-4:assert c.isValid()
            results.append(dict(zone=label,position=r['position'],part=r['id'],module=r['module'],overlap_mm3=v,hit=int(v>1.e-4)))
    write(out,'hermes_zones',results)
    baseline={r['position'] for r in read((Path(out)/'occupancy.csv').read_bytes()) if r['keepout']=='Hermes48' and r['flag']=='1'}
    for label in ['above357','outer357','outer365']:
        sel=[r for r in results if r['zone']==label and r['hit']]
        print(label,len(sel),sorted(set(r['module']for r in sel)),len(set(r['position']for r in sel)-baseline))
if __name__=='__main__':run(*sys.argv[1:])

