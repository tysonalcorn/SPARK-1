"""Detached electrically blank comparison, dimensions in mm. No device CAD or hardware control."""
import math,itertools,csv,sys
from pathlib import Path
import cadquery as c
c.Shape._bool_op.__defaults__=(False,)
out=Path(sys.argv[1]);out.mkdir(exist_ok=True,parents=True)
def B(x,y,z,X,Y,Z):return c.Solid.makeBox(X-x,Y-y,Z-z,(x,y,z))
def rod(x,y,z,r,h,d=(0,0,1)):return c.Solid.makeCylinder(r,h,(x,y,z),d)
def ring(x,y,z):return rod(x,y,z,4.5,.8).cut(rod(x,y,z-.1,2.15,1))
def nut(x,y):
    return c.Workplane('XY',origin=(x,y,-4)).polygon(6,14/math.sqrt(3)).extrude(3.2).val().cut(rod(x,y,-5,2,6))
def export(k,d):
    a=c.Compound.makeCompound(list(d.values()))
    assert a.isValid()
    c.exporters.export(a,str(out/(k+'.step')))
    t=c.importers.importStep(str(out/(k+'.step'))).val()
    assert t.isValid() and len(t.Solids())==len(d) and abs(a.Volume()-t.Volume())<.01
    for n,o in d.items():
        bb=o.BoundingBox()
        index.append([k,n,bb.xmin,bb.ymin,bb.zmin,bb.xmax,bb.ymax,bb.zmax,o.Volume()])
def table(n,header,a):
    with (out/(n+'.csv')).open('w',newline='')as f:
        w=csv.writer(f,lineterminator='\n'); w.writerow(header.split()+['release'])
        for r in a:w.writerow([round(q,6)if type(q)is float else q for q in r]+[0])
def test(stage,key,solid,d,ignore=()):
    bad=[];g=10.;closest='';vol=0
    bb=solid.BoundingBox()
    for k,s in d.items():
        if k in ignore:continue
        b=s.BoundingBox()
        if any(getattr(bb,a+'min')>=getattr(b,a+'max')+10 or getattr(bb,a+'max')<=getattr(b,a+'min')-10 for a in 'xyz'):continue
        q=solid.distance(s)
        if q<g:closest=k;g=q
        if q<.0001:
            u=sum(abs(t.Volume())for t in s.intersect(solid).Solids())
            if u>1e-5:bad.append(k);vol+=u
    checks.append([stage,key,len(bad),' '.join(bad),vol,g,closest])
index=[];checks=[];setup={}
base=B(-48,-64,0,48,64,25)
items={};lids={};screws={};washers={};under={};labels={};access={};collars={};loose={}
for tag,y,L,W,H,z,spacing,diam in [('sb',-32,48,35.1,15.9,8,19.1,6.2),('pp',32,24.6,16.8,8.4,15.5,8.4,4.0)]:
    labels[tag]=(y,L,W,H,z)
    base=base.cut(B(-L/2-.8,y-W/2-.8,z,L/2+.8,y+W/2+.8,26))
    # No contacts. The housings are retained by the walls. Two empty colour shells share a well.
    if tag=='sb':items['gray']=B(-24,y-17.55,z,24,y+17.55,z+15.9)
    else:
        items['red']=B(-12.3,y-8.4,z,12.3,y,z+8.4)
        items['black']=B(-12.3,y,z,12.3,y+8.4,z+8.4)
    lid=B(-47,y-28,25,47,y+28,29)
    for sign in (-1,1):
        Y=y+spacing*sign/2
        # Soft cord starts outside rear of housing, unconnected. No live pigtails.
        base=base.cut(B(-49,Y-diam/2-.8,z+(H-diam)/2-.8,-L/2,Y+diam/2+.8,26))
        items[tag+'_cord'+str(sign)]=rod(-63,Y,z+H/2,diam/2,63-L/2,(1,0,0))
        # Integral shoulders only on solid polymer gauges. No conductor or applied crimp.
        k=tag+'_cord'+str(sign)
        loose[k]=items[k]
        rad=5 if tag=='sb'else 3.4
        center=z+H/2
        base=base.cut(B(-39.6,Y-rad-.55,center-rad-.55,-34.4,Y+rad+.55,26))
        items[k]=items[k].fuse(rod(-39,Y,center,rad,4,(1,0,0))).clean()
        collars[k]=(Y,center,rad)
        yy=y+sign*(W/2+2.75)
        base=base.cut(B(-6,yy-3,z,6,yy+3,26))
        access[tag+str(sign)]=B(-4,yy-1.5,z+.5,4,yy+1.5,62)
    for x,Y in itertools.product((-36,36),(y-20,y+20)):
        key=tag+'_'+str(x)+'_'+str(Y)
        base=base.cut(rod(x,Y,-1,2.4,32))
        lid=lid.cut(rod(x,Y,-1,2.4,32))
        screws['bolt'+key]=rod(x,Y,-5.2,2,35).fuse(rod(x,Y,29.8,3.5,4)).clean()
        washers['top'+key]=ring(x,Y,29)
        under['under'+key]=ring(x,Y,-.8)
        under['nut'+key]=nut(x,Y)
    lids[tag+'_lid']=lid
setup={'block':base.clean()}|items|lids|washers|screws|under
assert all(len(v.Solids())==1 for v in setup.values())
for i,(k,s) in enumerate(setup.items()):test('installed',k,s,dict(list(setup.items())[:i]))
for k,s in screws.items():
    b=s.BoundingBox();x=(b.xmin+b.xmax)/2;y=(b.ymin+b.ymax)/2
    test('top access',k,rod(x,y,33.8,6,55),setup)
    test('nut access',k,rod(x,y,-48,6.5,47.2),setup,('nut'+k[4:],k))
for k,s in access.items():
    test('lid retained veto',k,s,setup)
    test('lid absent',k,s,{'block':base}|items)
for tag,(y,L,W,H,z)in labels.items():
    for d in (0,.4,.81):
        sweep=B(-L/2-d,y-W/2-d,z,L/2+d,y+W/2+d,62)
        test('drop '+str(d),tag,sweep,{'block':base})
    test('lift veto',tag,B(-L/2,y-W/2,z,L/2,y+W/2,50),lids)
    test('front veto',tag,B(-L/2,y-W/2,z,60,y+W/2,z+H),{'block':base})
    test('rear veto',tag,B(-60,y-W/2,z,L/2,y+W/2,z+H),{'block':base})
for k,s in items.items():
    if 'cord'not in k:continue
    b=loose[k].BoundingBox()
    Y,z,rad=collars[k]
    test('collar insertion',k,B(-39.4,Y-rad-.4,z-rad-.4,-34.6,Y+rad+.4,65),{'block':base})
    test('shoulder stop',k,s.translate((-1.5,0,0)),setup,(k,))
    test('cord insertion',k,B(b.xmin,b.ymin-.4,b.zmin-.4,b.xmax,b.ymax+.4,65),{'block':base})
    test('loose pullout envelope',k,B(-115,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax),setup,(k,))
export('housing',setup)
export('sequence',{k:t.translate((0,0, 28 if k in items else 52 if k in lids else 64 if k in washers else 107 if k in screws else -14 if k in under else 0))for k,t in setup.items()})
table('housing-index','pose id xmin ymin zmin xmax ymax zmax volume_mm3',index)
table('clearance','stage feature hits names overlap_mm3 gap_capped10 closest',checks)
for key in dict.fromkeys(q[0]for q in checks):
    t=[r for r in checks if r[0]==key]
    print(key,len(t),sum(i[2]>0 for i in t))
