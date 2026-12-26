"""R60 offline check. Provide EE58 tables/ directory. --cad also reads sibling STEP files."""
import argparse, csv, math, itertools
from pathlib import Path
ap = argparse.ArgumentParser(description=__doc__)
ap.add_argument('tables', type=Path)
ap.add_argument('--cad', action='store_true')
args = ap.parse_args()
def rows(name):
    with (args.tables / (name+'.csv')).open() as stream:
        return list(csv.DictReader(stream))
def boxes(name):
    return {r['id']:tuple(map(float,r['bounds'].split())) for r in rows(name)}
station, cargo = boxes('mounted58'), boxes('fastened58')
if args.cad:
    import cadquery as cq
    cq.Shape._bool_op.__defaults__=(False,)
    def load(name, table):
        craft = cq.importers.importStep(str(args.tables.parent/(name+'.step'))).val().Solids()
        assert len(craft)==len(table)
        data=dict(zip(table,craft))
        for name,solid in data.items():
            b=solid.BoundingBox()
            assert max(abs(a-c) for a,c in zip((b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax),table[name])) < .001
        return data
    M=load('mounted58',station)
    F=load('fastened58',cargo)
    def v(shape,other,x=0,y=0,z=0):
        return max(shape.translate((x,y,z)).intersect(other).Volume(),0)
    tests=0
def t(deg):return math.tan(math.radians(deg))
print('EE58 upright inert screens. Outward and vertical in mm. No release.')
gates=rows('new_gap')
assert len(gates)==48 and all(float(r['initial'])==0 and float(r['at2'])>0 for r in gates)
starts=[float(r['onset']) for r in gates]
print('48 keeper first overlaps %.4f to %.4f mm' % (min(starts),max(starts)))
for side,sgn,a,travel,name in [('D',1,268,205,'D_sled'),('U',-1,328,265,'U_pan')]:
    prefix=side+'58_'
    def box(n):
        b=(station|cargo).get(prefix+n,cargo[name])
        assert n=='pan' or prefix+n in (station|cargo)
        return (b[0],min(sgn*b[1],sgn*b[4])-a,b[2],b[3],max(sgn*b[1],sgn*b[4])-a,b[5])
    p=box('pan')
    depth=-p[1]
    left=box('channel0')
    free=box('saddle')[1]-p[4]
    thrust=box('bearing')[1]-box('collar0')[4]
    pin=box('pinstand')
    bed=box('bed')
    land=bed[4]-pin[1]
    assert free>max(starts)
    print(side,'outward lug float %.2f, added thrust clearance %.2f, pinstand footprint %.2f of %.2f' % (free,thrust,land,pin[4]-pin[1]))
    # 4.8 mm recessed side edges and 210 mm lip from the stepped geometry.
    catch=left[1]+4.8
    vert=p[2]-210
    cg=[.5+float(r['fore_ratio']) for r in rows('loss') if r['rail']==side]
    roll=left[1]+depth*max(cg)
    print(side,'first lip %.2f, fall %.2f, full CG range inside lower returns only after %.2f travel'%(catch,vert,roll))
    for setup,slope,off,flex in [('unregistered',.35,.60,.12),('levelled',.02,.05,.12),('worn',.05,.15,.30)]:
        entry=next(r for r in rows('angle_bound') if r['side']==side and r['setup']==setup)
        gap=.70-.19-flex-off-(255+travel+20)*t(slope)
        assert abs(float(entry['base'])-gap)<1e-7
        if setup=='levelled':
            print(side,'base clearance %.5f, zero at equal roll and pitch %.5f deg, total flex ceiling %.5f' % (gap, math.degrees(math.atan((.70-.19-flex-off)/(255+travel+20))), gap+flex))
    # Compare jack *differences*, independent of which origin the rigid bed pivots around.
    pts=[]
    for i in range(3):
        b=box('stud'+str(i))
        pts.append(((b[0]+b[3])/2,(b[1]+b[4])/2))
    spans=[max(x*t(.35)+q*y*t(.35) for x,y in pts)-min(x*t(.35)+q*y*t(.35) for x,y in pts) for q in (-1,1)]
    assumed=max(max(float(r[k]) for k in 'abc')-min(float(r[k]) for k in 'abc') for r in rows('jack_target'))
    print(side,'jack differential %.4f vs table %.4f, foot edge mismatch %.4f at combined tilt' % (max(spans),assumed,36*math.sqrt(2)*t(.35)))
    # Reversal of tilt, flat foot on floor or rigidly normal to the bed.
    if args.cad:
        pan=F[name]
        yoke=F[prefix+'saddle']
        for j in ('0','1'):
            channel=M[prefix+'channel'+j]
            draw=F[prefix+'draw'+j]
            for u,f in [(catch-.01,False),(catch+.01,True)]:
                assert (v(pan,channel,y=sgn*u,z=-vert-.1)>.0001)==f
                tests+=1
            for step,f in [(.60,False),(.61,True)]:
                assert (v(draw,yoke,x=step)>.0001)==f
                tests+=1
            for step,f in [(4.30,False),(4.40,True)]:
                assert (v(draw,yoke,z=-step)>.0001)==f
                tests+=1
        for u,f in [(free,False),(free+.01,True)]:
            assert (v(pan,yoke,y=sgn*u)>.0001)==f
            tests+=1
        stud=M[prefix+'stud0']
        mid=(bed[2]+bed[5])/2
        y=sgn*(a+pts[0][1])
        assert v(stud.rotate((0,y,mid),(1,y,mid),.35),M[prefix+'bed'])>4
        tests+=1
if args.cad:
    print('Additional STEP witnesses passed',tests)
print('Draw shoulder lateral nominal 0.60, down 4.30. No credit for a sliding screw as independent capture.')
