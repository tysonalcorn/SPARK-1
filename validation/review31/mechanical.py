"""Independent geometric checks for the public G32 mechanical interfaces."""
from pathlib import Path
from math import sin, radians, pi, hypot
from io import BytesIO
from zipfile import ZipFile
import argparse
import cadquery as cq
from verify import pin, main_model, bbox, overlap, rows, near, read_brep


def run(study, frame):
    root=Path(__file__).resolve().parents[2]
    pin(root/'cad/parts.csv','a953e1f41f9327ae8f9dc97c0417ffbbfe2c22795593163bc8547ecd3f5d9a50')
    pin(root/'cad/assembly.zip','ea5aa8b956abfd7414cc8233b25ba882d7dbc81c5b91636df28d951291dd7ccc')
    s=main_model(root)
    f=study/'results'
    pin(f/'fit.zip','cdc0d6bec1c8192c4e5d4d1ab0699c86fab65efa501b2ef8c35965f983a473f3')
    with ZipFile(f/'fit.zip') as z:
        assert z.read('interfaces.csv')==(f/'interfaces.csv').read_bytes()
        geom=cq.Shape.importBrep(BytesIO(z.read('interfaces.brep'))).Solids()
    additions={}
    mass=0.
    for part,r in zip(geom,rows(f/'interfaces.csv'),strict=True):
        n=r['id']
        assert part.isValid() and (n in s)==(r['kind']=='replace')
        assert abs(part.Volume()-float(r['new_volume']))<.001
        density=7.85 if n.startswith(('A32_','T29_ring')) else 2.7
        mass+=(part.Volume()-(s[n].Volume() if n in s else 0))*density/1000
        additions[n]=part
    scene={**s,**additions}
    assert len(geom)==len(additions)==19 and len(scene)==2041
    print('G32 interfaces / alternate count / delta g',len(geom),len(scene),round(mass,5))
    overlay={}
    def hits(tool, other):
        box=bbox(tool)
        return {n:round(v,6) for n,q in other.items()
                if near(box,limits[n]) and (v:=overlap(q,tool))>1e-5}

    limits={n:bbox(q) for n,q in scene.items()}
    if frame:
        h=frame/'results'
        pin(h/'Direct.zip','651df35ae3185a6b5ccff06eddb8243231164105b34edf924b636cf4e00a4c23')
        overlay=dict(zip((r['id'] for r in rows(h/'add.csv')),read_brep(h/'Direct.zip'),strict=True))
        limits.update({n:bbox(q) for n,q in overlay.items()})
        assert len(overlay)==84 and not any(hits(p,overlay) for p in additions.values())
        print('overlay, static boxes screened / intersections',len(overlay)*len(additions),0)
        for y,z,x,r,length,key in [(-124,425.5,162,2.5,127,'D31_R_post1'),
                                    (-124,435.5,162,2.5,127,'D31_R_post1'),
                                    (-140,445,191,1.5,125,'D31_R_inner')]:
            probe=cq.Solid.makeCylinder(r,length,(x,y,z),(-1,0,0))
            print('overlay tray tool',x,y,z,key,round(overlap(probe,overlay[key]),6))

    both={**scene,**overlay}
    count=0
    for x in (-35.6,10.4):
        for z in (777,817):
            def stem(y,r,l):
                return cq.Solid.makeCylinder(r,l,(x,y,z),(0,1,0))
            assert not hits(stem(-129,2.5,123),both)
            assert not hits(stem(-129,4.25,23),both)
            clash=hits(stem(-6,2.5,290),both)
            assert clash.get('U24_web_L',0)>58
            print('local clear, outside blocked at X Z / mm3',x,z,clash)
            # Driver package enters along +X, then lowers, then moves toward -Y.
            # Model only the portion outboard of the screw head face during seating.
            for y0,y1,w in [(-80,-59,12),(-59,6,7),(6,76,32)]:
                legs=[(-250,x,817,817,y0),(x,x,z,817,y0),(x,x,z,z,max(-129,y0-70))]
                for i,(x0,x1,z0,z1,ymin) in enumerate(legs):
                    gauge=cq.Solid.makeBox(x1-x0+w,y1-ymin,z1-z0+w,(x0-w/2,ymin,z0-w/2))
                    blocked=hits(gauge,both)
                    allowed={'T8_U2_rear_L','T8_U2_rear_R'} if i==0 else set()
                    assert set(blocked)<=allowed,(x,z,i,blocked)
                    count+=1
    print('rear package sweeps, clear with rear pair absent',count)
    m=10.277*(5+1)/1*1.5
    print('average N m / single station N / separate torsion N',
          round(m,4),round(m/.04,4),round(m/(4*hypot(.023,.020)),4))

    clashes=[]
    for a in rows(f/'arm.csv'):
        if a['kind']!='withdrawal':
            continue
        moving=scene[a['part']].translate((0,float(a['dy_mm']),0))
        v=overlap(scene[a['counterpart']],moving)
        assert v>.4 and abs(v-float(a['overlap_mm3']))<.001
        clashes.append(v)
    assert len(clashes)==17
    print('actual screw witnesses / min / max mm3',len(clashes),round(min(clashes),6),round(max(clashes),6))

    # Move one sleeve in the opposite direction to rolling the yoke.
    sleeve='T28_beam0'
    for label,table in [('parked',s),('fit',scene)]:
        beam=table[sleeve]
        radius=(bbox(beam)[4]-bbox(beam)[1])/2
        bore=table['T29_yoke']
        # An axial end face touches. Use the radial wall at the outer station.
        bores=[f._geomAdaptor().Cylinder() for f in bore.Faces() if f.geomType()=='CYLINDER']
        outer={round(c.Radius(),6) for c in bores
               if abs(c.Location().Y()+57)<1e-4 and abs(c.Location().Z()-453)<1e-4}
        assert 8.42 in outer, outer
        gap=8.42-radius
        for a in (.021,.10,.20,.25):
            moved=beam.rotate((0,0,453),(1,0,453),-a)
            v=overlap(moved,bore)
            room=gap-114*sin(radians(a/2))
            assert (room<0)==(v>1e-6)
            original=next(r for r in rows(f/'tray.csv') if r['part']==sleeve and
                          r['version']==label and float(r['roll_deg'])==a)
            assert abs(float(original['spare_mm'])-room)<1e-5
            print('sleeve',label,a,'radial / residual mm / overlap mm3',
                  round(gap,6),round(room,6),round(v,6))
    def ratio(p):
        return (16.4**p-10**p)/(16.8**p-10**p)
    print('loss percent area / EI / increase percent elastic deflection at equal force',
          round((1-ratio(2))*100,4),round((1-ratio(4))*100,4),round((1/ratio(4)-1)*100,4))

    # Perturb screw along the blind receiver axis, holding the receiver fixed.
    tips=[]
    shifted=[]
    for side,sign in [('L',1),('R',-1)]:
        face=s[f'G25_{side}_face']
        pilot=s[f'G25_{side}_pilot']
        for end,dx in [('fore',-.14),('aft',.14)]:
            plate=s[f'G30_{side}_{end}_carrier']
            alt=plate.translate((dx,0,0))
            shifted.append(overlap(alt,pilot))
            assert abs(plate.distance(pilot)-.10)<1e-5
            for i in (0,1):
                bolt=s[f'G25_{side}_{end}_M8_{i}']
                rail_screw=s[f'G30_{side}_{end}_M6_{i}']
                assert max(overlap(alt,q) for q in (bolt,rail_screw))<1e-5
                assert bolt.distance(plate)<1e-6 and overlap(face,bolt)<1e-5
                tips.append(overlap(face,bolt.translate((0,.02*sign,0))))
                if frame:
                    outer=overlay[f'D31_{side}_outer']
                    air=bolt.distance(outer)
                    assert abs(air-.0625)<1e-5
                    assert abs(overlap(face,bolt.translate((0,air*sign,0)))-pi)<1e-4
    assert max(abs(t-.02*pi*16) for t in tips)<1e-4
    assert max(abs(v-10.164633) for v in shifted)<.0001
    print('M8 tips / minimum overlap at 0.02 mm / pilot overlaps at 0.14 mm, mm3',
          len(tips),round(min(tips),6),[round(v,6) for v in shifted])
    if frame:
        print('S31 closing 0.0625 mm seat gap requires tip overlap mm3',round(pi,6))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('study',type=Path)
    ap.add_argument('--frame',type=Path)
    args=ap.parse_args()
    run(args.study,args.frame)
