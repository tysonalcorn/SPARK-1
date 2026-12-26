# SPDX-License-Identifier: MIT
"""G43 independent containment question for the two S43 digital specimens. No release."""
import cadquery as cq
import io,math,sys,zipfile
from pathlib import Path
from itertools import product
from common import PINS,get,member,read,write

A=[(24,10),(115,10),(205,10)]
B=[(10,78),(10,145),(10,223)]
def cyl(x,y,z0,z1,d):
    return cq.Solid.makeCylinder(d/2,z1-z0,(x,y,z0))
def valid(q):
    assert q.isValid() and len(q.Solids())==1
    return q.Solids()[0]
def overlap(q,u):
    if q.BoundingBox().xmax<=u.BoundingBox().xmin or u.BoundingBox().xmax<=q.BoundingBox().xmin:return 0.
    return sum(abs(s.Volume()) for s in q.intersect(u).Solids())
def assembly(src,case):
    parts=read(get(src,case+'.csv'))
    bodies=cq.Shape.importBrep(io.BytesIO(member(src,case+'.zip','assembly.brep'))).Solids()
    for r,b in zip(parts,bodies,strict=True):assert abs(float(r['mm3'])-b.Volume())<.1
    return {r['id']:b for r,b in zip(parts,bodies,strict=True)}
def gauge():
    # Through-thread represented as a clearance line at major diameter. No thread engagement credit.
    base=cq.Solid.makeBox(304.8,304.8,12.7,(-37,-27.4,-12.7))
    new={}
    for i,(x,y) in enumerate(A+B):
        base=base.cut(cyl(x,y,-13,1,6.0))
        bolt=cyl(x,y,-11.25,0,6).fuse(cyl(x,y,0,25,8)).fuse(cyl(x,y,25,30.4,13))
        void=cq.Workplane('XY',origin=(x,y,28.4)).polygon(6,4/math.cos(math.pi/6)).extrude(3).val()
        new['shoulder'+str(i)]=valid(bolt.cut(void))
        new['collar'+str(i)]=valid(cyl(x,y,21,25,16).cut(cyl(x,y,20,26,8.4)))
    return {'plate':valid(base)}|new
def main(src,out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    tool=[]; seats=[]; bearing=[]; holder=gauge()
    write(out,'jig', [dict(id=k,mm3=u.Volume(),zmin=u.BoundingBox().zmin,zmax=u.BoundingBox().zmax) for k,u in holder.items()])
    for case,n in [('corner43',6),('panel43',3)]:
        p=assembly(src,case);p={k:v for k,v in p.items() if k=='clear_guard' or (not k.startswith(('washer','keeper','bolt')) and k!='bed') or k in ('boltA','boltB')}
        assert len(p)==(8 if n==6 else 19)
        g={k:v for k,v in holder.items() if k=='plate' or int(k[-1])<n}
        for k,q in g.items():
            for j,u in p.items():
                v=overlap(q,u)
                seats.append(dict(case=case,gauge=k,id=j,mm3=v,hit=int(v>1e-5)))
        for i,(x,y) in enumerate((A+B)[:n]):
            for name,dct in [('after panel',p),('before skin',{k:v for k,v in p.items() if not k.startswith(('T9_','section_'))})]:
                for diam in [8,16]:
                    path=cyl(x,y,30.4,155,diam)
                    for motion,d in [('driver',path),('withdrawal',cyl(x,y,30.4,74,16.4))]:
                        if motion=='withdrawal' and diam>8:continue
                        hits=[k for k,u in dct.items() if k!='clear_guard' and overlap(d,u)>1e-5]
                        tool.append(dict(case=case,phase=name,position=i,sweep=motion,d_mm=diam if motion=='driver' else 16.4,hits=len(hits),items=' '.join(hits)))
            r=p['railA' if i<3 else 'railB'] if case=='corner43' else p['sample230']
            for delta in [-.9,0,.9]:
                for dd in [15.6,16.4]:
                    # Transverse eccentric gauge across the slotted surface.
                    a,b=(x,y+delta) if i<3 else (x+delta,y)
                    probe=cyl(a,b,19.95,20.1,dd).cut(cyl(a,b,19.9,20.2,8.5))
                    area=overlap(probe,r)/.05
                    bearing.append(dict(case=case,position=i,offset=delta,outer=dd,projected_mm2=area))
    for k,v in [('interface',seats),('approach',tool),('land',bearing)]:write(out,k,v)
    compound=cq.Compound.makeCompound(list(holder.values()))
    compound.exportStep(str(out/'service-gauge.step'))
    rt=cq.importers.importStep(str(out/'service-gauge.step')).val().Solids()
    assert len(rt)==13
    for a,b in zip(holder.values(),rt,strict=True):
        assert b.isValid() and abs(a.Volume()-b.Volume())<.01 and (a.Center()-b.Center()).Length<.001
    print('intersections',[(a['case'],a['id'],a['gauge'],a['mm3']) for a in seats if a['hit']][:8])
    print('tool',[(x['case'],x['phase'],x['position'],x['items']) for x in tool if x['hits']][:10])
    print('contact',min(x['projected_mm2'] for x in bearing))
if __name__=='__main__':main(*sys.argv[1:])
