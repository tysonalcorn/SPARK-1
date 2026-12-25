"""Independent S31 fixture boundary, projected bearing and cassette review."""
from math import pi
from io import BytesIO
from zipfile import ZipFile
from pathlib import Path
import argparse
import cadquery as cq
from verify import pin, rows, read_brep, bbox, near, overlap, main_model


def fixture(f,post):
    cases=rows(f/'budget.csv')
    states=rows(f/'states.csv')
    for r in rows(f/'floor.csv'):
        if r['frame']!='S31':
            continue
        M,=[float(k['total_kg']) for k in cases if k['scope']=='base targets' and
            k['base']==r['base'] and k['tier']==r['tier']]
        row,=[k for k in states if k['tier']==r['tier'] and not float(k['removed_kg'])]
        m,x,h=(float(row[k]) for k in ['S31_kg','x_mm','z_mm'])
        # Net overturning torque about the forward edge. Place all other mass at
        # the extreme rear, at ground level. Ideal bound on a vertical rear tie.
        deficit=3*9.81*(m*(x-240+h)-(M-m)*497)/1000
        assert abs(deficit-float(r['minimum_external_Nm']))<.001 and deficit>0
        print('floor',r['tier'],r['base'],'Nm, ideal vertical tie N at -257',
              round(deficit,4),round(deficit/.497,3))

    # Check the approximation using an undrilled slice adjacent to the first key.
    slab=cq.Solid.makeBox(6,3.66,1,(-65,125,310))
    land=slab.intersect(post)
    area=land.Volume()
    c=land.Center().y-125
    assert abs(area-(6*3.66-pi*2.095**2/2))<1e-5
    assert abs(c-(3*3.66**2-2*2.095**3/3)/area)<1e-5
    q=6108.772/2
    def bearing(a,y):
        # Two opposed walls at +/-y about the center, load ordinate +11.5.
        near_force=(q+11.5*q/y)/2
        assert near_force>q
        return near_force/a
    low=bearing(area,c)
    high=bearing(6*1.565,2.8775)
    assert abs(high-float(rows(f/'upper-joint.csv')[0]['Z_land_MPa']))<.001
    print('wall area mm2, centroid mm, near pressures MPa, single-key strip MPa',
          *(round(v,5) for v in [area,c,low,high,2*high]))
    print('nominal two-key material comparison N full/strip',
          *(round(2*q*172.37/p,3) for p in (low,high)))
    a=rows(f/'tools.csv')
    solid={r['test'] for r in a if r['part']!='D24_exclusion' and float(r['overlap_mm3'])>.001}
    reserved={r['test'] for r in a if r['part']=='D24_exclusion' and float(r['overlap_mm3'])>.001}
    stock=rows(f/'stock.csv')
    subtotal=sum(float(r['historic_pack_USD']) for r in stock if r['historic_pack_USD']!='OPEN')
    print('tools blocked by solids / reservation only',len(solid),len(reserved-solid),
          'historical subset USD / open',round(subtotal,2),sum(r['historic_pack_USD']=='OPEN' for r in stock))


def cassette(f,frame,mech,bay):
    root=Path(__file__).resolve().parents[2]
    pin(root/'cad/assembly.zip','ea5aa8b956abfd7414cc8233b25ba882d7dbc81c5b91636df28d951291dd7ccc')
    pin(root/'cad/parts.csv','a953e1f41f9327ae8f9dc97c0417ffbbfe2c22795593163bc8547ecd3f5d9a50')
    scene=main_model(root)
    pack={r['id'] for r in rows(root/'cad/parts.csv') if r['module']=='03-battery'}
    removed={r['id'] for r in rows(f/'changes.csv') if r['id'] in scene}
    assert len(removed)==59 and len(pack)==44
    for n in removed|pack|{'T8_L1_leaf','T8_L1_rear_L','T8_L1_rear_R'}:
        del scene[n]
    fit=mech/'results/fit.zip'
    pin(fit,'cdc0d6bec1c8192c4e5d4d1ab0699c86fab65efa501b2ef8c35965f983a473f3')
    with ZipFile(fit) as z:
        add=cq.Shape.importBrep(BytesIO(z.read('interfaces.brep'))).Solids()
    arm=dict(zip([r['id'] for r in rows(mech/'results/interfaces.csv')],add,strict=True))
    pin(bay/'Fixed31.step','69922620ebdbf6a33398c0c4fedf2b10cc121b7fa81b77a811a6896575f34821')
    power=dict(zip([r['id'] for r in rows(bay/'parts.csv')],
                   cq.importers.importStep(str(bay/'Fixed31.step')).solids().vals(),strict=True))
    boxes={n:bbox(s) for n,s in {**frame,**power,**arm}.items()}
    for k,v in ((power,frame),(power,arm),(frame,arm)):
        assert all(overlap(i,j)<1e-5 for a,i in k.items() for b,j in v.items() if near(boxes[a],boxes[b]))
        print('alternative pairs / clashes',len(k)*len(v),0)
    scene.update(frame)
    scene.update(arm)
    moving={k:v for k,v in power.items() if not k.startswith('slot_anchor')}
    assert len(scene)==2019 and len(moving)==25
    parked={k:bbox(v) for k,v in scene.items()}
    distances=[]
    for label,q in moving.items():
        x,y,z,X,Y,Z=bbox(q)
        # Supersets for all ±2 lateral, 6..7 rise before 500 forward travel.
        for stage,dx,zmin in [('raise',0,0),('travel',500,6)]:
            tool=cq.Solid.makeBox(X-x+dx,Y-y+4,Z-z+7-zmin,(x,y-2,z+zmin))
            bounds=bbox(tool)
            for n,b in parked.items():
                if near(bounds,b,1.001):
                    assert overlap(tool,scene[n])<1e-5,(label,n,stage)
                    distances.append((round(tool.distance(scene[n]),5),stage,label,n))
    for row in sorted(distances):
        if row[0]<=1.001:
            print('critical clearance mm',*row)
    assert min(row[0] for row in distances if row[1]=='travel')==1.0
    assert {(m,n) for gap,stage,m,n in distances if gap==0}=={('pan','rib-00'),('pan','rib-01')}
    screw=moving['lower_screw_fore_L']
    for lift in (1,5,6,7,8):
        witness=screw.translate((24,0,lift))
        rib=scene['rib-01']
        print('rise / head vs rib gap mm / intersection mm3',lift,
              round(witness.distance(rib),5),round(overlap(witness,rib),5))
    for dz in (7,8,8.25):
        guard=moving['service_guard'].translate((108,2,dz))
        post=scene['J24_returnL1']
        print('rise / guard vs return gap mm / intersection mm3',dz,
              round(guard.distance(post),5),round(overlap(guard,post),5))
    print('sweep comparisons per stage',len(parked)*len(moving))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('frame',type=Path)
    ap.add_argument('--bay',type=Path)
    ap.add_argument('--mechanical',type=Path)
    args=ap.parse_args()
    f=args.frame/'results'
    pin(f/'Direct.zip','651df35ae3185a6b5ccff06eddb8243231164105b34edf924b636cf4e00a4c23')
    direct=dict(zip([r['id'] for r in rows(f/'add.csv')],read_brep(f/'Direct.zip'),strict=True))
    fixture(f,direct['D31_L_post0'])
    if args.mechanical and args.bay:
        cassette(f,direct,args.mechanical,args.bay)
    elif args.mechanical or args.bay:
        ap.error('Supply both overlay directories or omit both')
