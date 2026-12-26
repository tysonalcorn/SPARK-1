"""Detached, mutually exclusive coupons. All vendor-like parts are parameterized gauges."""
from vehicle import *
import math
def one(v):
    assert v.isValid()and len(v.Solids())==1
    return v.Solids()[0]
def poly(x,X,points):return yz(x,X,points)
def drilled(v,pairs,d):
    for x,y in pairs:v=v.cut(cyl(x,y,-1,22,d))
    return one(v)
AA=[(24,10),(115,10),(205,10)]
BB=[(10,78),(10,145),(10,223)]
def profile():
    # X longitudinal. Diagonal endpoints, root blends and edge treatments not toleranced by this comparison.
    body=box(0,0,0,230,20,20)
    section=[(3,11),(3,8),(6,8),(6,7),(3,4),(-3,4),(-6,7),(-6,8),(-3,8),(-3,11)]
    s=poly(-1,231,[(10+u,10+v) for u,v in section])
    for angle in (0,90,180,270):body=body.cut(s.rotate((0,10,10),(1,10,10),angle))
    return one(body.cut(rod((-1,10,10),(1,0,0),4.2,232)))
def leg(foot=True):
    # Represent the supplier side-tab bracket by the dimensioned flats, side limits and provisional tabs.
    q=box(20,20,0,40,24.5,20).fuse(box(20,20,0,24.5,50,20))
    for z in (0,18):
        f=cq.Workplane('XY',origin=(0,0,z)).polyline([(24.5,24.5),(40,24.5),(24.5,50)]).close().extrude(2).val()
        q=q.fuse(f)
    for x in (23,37):q=q.fuse(box(x-1,19,7.3,x+1,20,12.7))
    for y in (26,45):q=q.fuse(box(19,y-1,7.3,20,y+1,12.7))
    return one(q.cut(rod((30,17,10),(0,1,0),5.2,9)).cut(rod((17,38,10),(1,0,0),5.2,9)).clean())
def nut(endwidth):
    sec=[(10-endwidth/2,14.7),(10+endwidth/2,14.7),(15,17.6),(15,18),(12.9,18),(12.9,18.8),(7.1,18.8),(7.1,18),(5,18),(5,17.6)]
    q=poly(25,35,[(y,z)for z,y in sec]).cut(rod((30,13,10),(0,1,0),5,9))
    return one(q)
def screw():
    q=rod((30,14.5,10),(0,1,0),5,10).fuse(rod((30,24.5,10),(0,1,0),8.5,5))
    socket=cq.Workplane('XZ',origin=(30,29.7,10)).polygon(6,4/math.cos(math.pi/6)).extrude(2.7).val()
    return one(q.cut(socket))
def turn(v):return one(v.rotate((0,0,0),(1,1,0),180).translate((0,8,20)))
def primary():
    a=profile()
    q={'railA':drilled(a,AA,9.4),'railB':drilled(a.rotate((0,0,0),(0,0,1),90).translate((20,20,0)),BB,9.4),'angle':leg()}
    for name,v in [('bolt',screw()),('nut',nut(5.0))]:
        q[name+'A']=v;q[name+'B']=turn(v)
    return q
def panel():
    root=Path('../s42/results')
    q=readin(root/'local.csv',root/'local.zip')
    p={}
    for n,v in list(q.items())[:18]:
        # Old z -> x, x -> y, y -> z
        w=v.rotate((0,0,0),(1,1,1),120).translate((-570,72,-115))
        p[n]=drilled(w,AA,9.4) if n=='sample230'else w
    return p
def fixture(both):
    slab=box(-37,-27.4,-6.35,267.8,277.4,0)
    pins={}
    for j,(x,y) in enumerate(AA+BB):
        slab=slab.cut(cyl(x,y,-7,1,9)).cut(cone(x,y,-6.35,-2.135,16.43,8))
        if j>=3 and not both:continue
        head=cone(x,y,-6.35,-2.135,16.43,8).fuse(cyl(x,y,-2.135,38.65,8))
        hexagon=cq.Workplane('XY',origin=(x,y,-6.45)).polygon(6,5/math.cos(math.pi/6)).extrude(3.1).val()
        pins[f'bolt{j}']=one(head.cut(hexagon))
        pins[f'washer{j}']=one(cyl(x,y,20.75,22.35,16).cut(cyl(x,y,20.6,22.5,8.4)))
        pins[f'keeper{j}']=one(cq.Workplane('XY',origin=(x,y,22.35)).polygon(6,13/math.cos(math.pi/6)).extrude(8).val().cut(cyl(x,y,21,32,8)))
    # Clear box guard envelope for a closed inspection only. No anchorage, seam, latch or impact credit.
    cover=box(-26,-23,0,255,272,72).cut(box(-22,-19,-1,251,268,68))
    return {'bed':one(slab),'clear_guard':one(cover)}|pins
def check(group,p,out):
    save(group,[dict(id=k,bounds=txt(bb(q)),mm3=round(q.Volume(),6),release=0)for k,q in p.items()])
    writezip(p,group)
    b=readin(D/(group+'.csv'),D/(group+'.zip'))
    with tempfile.TemporaryDirectory()as tmp:
        file=Path(tmp)/'plate.step'
        file.write_bytes(zipfile.ZipFile(D/(group+'.zip')).read('assembly.step'))
        x=cq.importers.importStep(str(file)).val().Solids()
        for z,w in zip(x,b.values(),strict=True):
            assert z.isValid() and w.isValid() and abs(z.Volume()-w.Volume())<.1 and abs(bb(z)-bb(w)).max()<.005
    for j,(k,v)in enumerate(p.items()):test(out,group+' seated',k,v,dict(list(p.items())[:j]))
if __name__=='__main__':
    q=primary();p=panel();o=[]
    for group,m in [('corner43',q),('panel43',p)]:
        full=m|fixture(group=='corner43')
        check(group,full,o)
        bare={k:v for k,v in full.items()if k!='clear_guard'}
        for j,(x,y)in enumerate(AA+(BB if group=='corner43'else [])):
            test(o,group+' top tool before guard',str(j),cyl(x,y,22.36,160,19.5),{k:v for k,v in bare.items()if k not in (f'keeper{j}',f'bolt{j}')})
        if group=='corner43':
            for dia in [4.65,10,19]:
                for label,v in [('A',rod((30,29.51,10),(0,1,0),dia,185)),('B',rod((29.51,38,10),(1,0,0),dia,185))]:test(o,group+' tool '+str(dia),label,v,bare)
            for w in [4.6,5,5.4,5.8,6]:
                test(o,'nut nose width '+str(w),'nominal',nut(w),{'A':q['railA']})
            for ang,off in product((0,.25,.5,1,2.5),[0,.05,.1]):
                v=screw().rotate((30,24.5,10),(31,24.5,10),ang).translate((0,0,off))
                test(o,f'CBM tilt {ang} bias {off}','A',v,{'A':q['railA'],'angle':q['angle']})
        else:
            for k,v in p.items():
                if k.endswith('M3')or k.startswith('spacer_M5'):
                    a=bb(v);x,y=(a[:2]+a[3:5])/2
                    test(o,'panel tool before cover'if k.endswith('M3')else 'backing before skin',k,cyl(x,y,a[5]+.01,150,5.6 if k.endswith('M3')else 9.5),{n:u for n,u in bare.items()if k.endswith('M3')or not n.startswith(('T9','section'))})
        # Pure-axis first-contact on a loose member, no bracket/clamp credit.
        for k,v in m.items():
            if k not in ('railA','sample230','railB'):continue
            for miss in range(4):
                target={n:u for n,u in bare.items()if n.startswith(('bolt','washer'))and n[-1].isdigit()and (int(n[-1])%3!=miss or miss==3)}
                for axis,delta in [(0,.8),(1,.8),(2,.85)]:
                    trans=[0,0,0];trans[axis]=delta
                    test(o,f'keeper translation {axis} missing {miss}',k,v.translate(tuple(trans)),target)
    save('containment',o);counts(o)
