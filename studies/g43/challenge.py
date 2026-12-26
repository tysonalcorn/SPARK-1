# SPDX-License-Identifier: MIT
"""Joint and depth screens against the original frozen inputs."""
from fixture import *
from math import tan,radians
def side(src,dst):
    parts=read(get(src,'parts.csv'))
    solids=cq.Shape.importBrep(io.BytesIO(member(src,'assembly.zip','assembly.brep'))).Solids()
    # Analytic challenge volume. FOV rays above deck, horizontal FOV symmetric around +X.
    X=430; width=(X-208)*tan(radians(147/2));z=76+(X-208)*tan(radians(71))
    a=cq.Workplane('XY').polyline([(208,0),(X,-width),(X,width)]).close().extrude(800).val()
    b=cq.Workplane('XZ').polyline([(208,76),(X,76),(X,z)]).close().extrude(850,both=True).val()
    field=a.intersect(b).intersect(cq.Solid.makeBox(900,1400,600,(-400,-700,277)))
    assert field.isValid() and field.Volume()>0
    rows=[]
    for r,s in zip(parts,solids,strict=True):
        box=s.BoundingBox()
        if r['module'] not in ('05-tray','08-shell') or box.zmax<=277 or box.xmax<=208 or box.zmin>z: continue
        for dx in ([0,-10,-20,-30]if r['module']=='05-tray'else [0]):
            v=overlap(field,s.translate((dx,0,0)))
            rows.append(dict(module=r['module'],position=r['position'],id=r['id'],offset=dx,intersect_mm3=v,hit=int(v>1e-5)))
    write(dst,'field',rows)
    for mod in ['05-tray','08-shell']:
        for dx in [0,-10,-20,-30]:
            a=[r for r in rows if r['module']==mod and r['offset']==dx]
            if a:print(mod,dx,sum(r['hit']for r in a),max(r['intersect_mm3']for r in a),flush=True)
def holds(src,dst):
    q=gauge();rows=[];lost=[];assemblypath=[]
    for case,rails in [('corner43',['railA','railB']),('panel43',['sample230'])]:
        p=assembly(src,case)
        for rail in rails:
            a=rail!='railB';ids=[0,1,2]if a else [3,4,5]
            for i in ids:
                x,y=(A+B)[i]
                # Approach of shaft and spacer from above, before head/button fit.
                bolt=cyl(x,y,0,110,8)
                head=cyl(x,y,21,110,16.4)
                for stage in ['open','skin']:
                    obs={n:u for j,(n,u) in enumerate(p.items()) if j<(7 if case=='corner43'else 18)and (stage=='skin'or not n.startswith(('T9_','section_')))}
                    blockers=[k for k,v in obs.items()if overlap(bolt,v)+overlap(head,v)>1e-5]
                    assemblypath.append(dict(case=case,rail=rail,idx=i,stage=stage,intersections=len(blockers),ids=' '.join(blockers)))
            for k,d in [(0,.75),(0,-.75),(1,.75),(1,-.75),(2,.95),(2,1.05)]:
                move=[0,0,0];move[k]=d;u=p[rail].translate(tuple(move))
                group={}
                for i in ids:
                    v=overlap(u,q['collar'+str(i)])+overlap(u,q['shoulder'+str(i)])
                    rows.append(dict(case=case,rail=rail,axis=k,delta=d,index=i,intersect_mm3=v))
                    group[i]=v
                for missing in ids+[-1]:
                    hits=sum(int(v>1e-5) for i,v in group.items() if i!=missing)
                    lost.append(dict(case=case,rail=rail,axis=k,delta=d,missing=missing,hits=hits,as_expected=int((hits>0)==(k<2 or d>1))))
    write(dst,'capture',rows);write(dst,'loss',lost);write(dst,'insertion',assemblypath)
    print(sum(a['as_expected']for a in lost),len(lost),[a for a in assemblypath if a['intersections']])
if __name__=='__main__':side(*sys.argv[1:]);holds(*sys.argv[1:])
