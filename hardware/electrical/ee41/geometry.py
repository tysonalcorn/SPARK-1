"""Compare fresh inert studies against S40. No hardware commands."""
from pathlib import Path
import cadquery as cq
import sys,hashlib,math,zipfile,io,csv
cq.Shape._bool_op.__defaults__=(False,)
V=cq.Vector
archive,out=map(Path,sys.argv[1:])
out.mkdir(exist_ok=True,parents=True)
def rows(name,head,items):
    with (out/(name+'.csv')).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(head.split()+['release'])
        for r in items:
            assert len(head.split())==len(r)
            w.writerow([round(t,6) if isinstance(t,float)else t for t in r]+[0])
def verify(b,h):
    assert hashlib.sha256(b).hexdigest()==h
    return io.BytesIO(b)
with zipfile.ZipFile(verify(archive.read_bytes(),'ebd70ec304605c3375ce41aead01f885956cc0ba5fba8caa0bc8e0a9f45c440f'))as z:
    r='studies/s39/results/'
    with zipfile.ZipFile(verify(z.read(r+'parked.zip'),'894927d48fbc5611517a5a6c7407492db77a5d15ded50149ec5e818d70860020'))as v:
        idx=list(csv.DictReader(io.TextIOWrapper(verify(z.read(r+'combined.csv'),'e96cff524af32fb02304e52e77962a9fbc68f1e0e2694ac7c2238ba649d62e0a'))))
        d=dict(zip([q['id']for q in idx],cq.Shape.importBrep(io.BytesIO(v.read('assembly.brep'))).Solids(),strict=True))
assert len(d)==2343
def box(x,y,z,X,Y,Z):return cq.Solid.makeBox(X-x,Y-y,Z-z,(x,y,z))
def cyl(x,y,z,r,h,a=(0,0,1)):return cq.Solid.makeCylinder(r,h,(x,y,z),a)
def bb(s):
    b=s.BoundingBox()
    return (b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax)
def near(a,b,h):return all(a[i]<b[i+3]+h and b[i]<a[i+3]+h for i in range(3))
B={k:tuple(map(float,t['bounds'].split()))for k,t in zip(d,idx)}
def check(k,s,parts=d,boxes=B,band=.1,skip=()):
    found=[];A=bb(s)
    for n,t in parts.items():
        if n in skip or not near(A,boxes[n],band):continue
        gap=s.distance(t)
        if gap>band:continue
        vol=sum(abs(v.Volume())for v in s.intersect(t).Solids()) if gap<1e-6 else 0
        found.append([k,n,gap,vol])
    return found
def save(name,parts):
    comp=cq.Compound.makeCompound(list(parts.values()))
    assert comp.isValid()
    comp.exportBrep(str(out/(name+'.brep')))
    assert len(cq.Shape.importBrep(str(out/(name+'.brep'))).Solids())==len(parts)
    rows(name,'part xmin ymin zmin xmax ymax zmax mm3',[[k,*bb(t),t.Volume()]for k,t in parts.items()])
    if name=='station':
        cq.exporters.export(comp,str(out/'station.step'))
        i=cq.importers.importStep(str(out/'station.step')).val()
        assert len(i.Solids())==len(parts)and abs(i.Volume()-comp.Volume())<.01
print('inputs matched',len(d),flush=True)
# Independent service comparison. Retain both previous S39 line reservations.
# Proxies derived from the earlier interface only. No EE38 or EE40 geometry assumed.
refs={'Q1':box(109,-17.5,68,178,17.5,153),'floor':box(100,-75,35,185,75,36.5),
      'DIN':box(101.5,-50,93,109,50,128),'back_max':box(99.5,-54,81,117.5,54,232),
      'G39_yoke_drop':box(155,-43,179.2,179,43,232),
      'G39_yoke_forward':box(155,-43,179.2,419,43,205.5),
      'C39_rear':box(-412,-103,430,5,113,536),
      'C39_plugs':box(-410,-87,438,-47,92,526)}
def route(sign):
    x=209 if sign>0 else 221
    y=8.75*sign
    z=157 if sign>0 else 147.5
    a=17 if sign>0 else 5
    u=101.2
    E=[]
    pos=V(117,y,68)
    def line(p):
        nonlocal pos
        if (p-pos).Length>1e-7:E.append(cq.Edge.makeLine(pos,p))
        pos=p
    def arc(mid,p):
        nonlocal pos
        E.append(cq.Edge.makeThreePointArc(pos,mid,p));pos=p
    def turns(points,radii):
        P=[pos]+[V(*p)for p in points]
        for i,r in enumerate(radii,1):
            c=P[i];h=(P[i-1]-c).normalized();j=(P[i+1]-c).normalized()
            assert abs(h.dot(j))<1e-8 and (c+h*r-pos).dot(h)<1e-7
            line(c+h*r);arc(c+(h+j)*(r*(1-2**-.5)),c+j*r)
        line(P[-1])
    turns([(117,y,43),(x,y,43),(x,y,z),(x,u,z),(a,u,z),(a,u,193)],[22,32,32,32,32])
    def shift(X,Y):
        s=V(X-pos.x,Y-pos.y,0);j=s.normalized()
        angle=math.acos(1-s.Length/64)
        def delta(t):return j*(32*(1-math.cos(t)))+V(0,0,32*math.sin(t))
        stop=pos+delta(angle)*2
        arc(pos+delta(angle/2),pos+delta(angle))
        arc(stop-delta(angle/2),stop)
    shift(a,108)
    line(V(a,108,244))
    shift(28+5*sign,99.5)
    assert pos.z<294
    line(V(pos.x,pos.y,297))
    for e1,e2 in zip(E,E[1:]):assert e1.tangentAt(1).dot(e2.tangentAt(0))>.999999
    return E
def tube(wire,radius):
    return cq.Workplane(cq.Plane(wire.startPoint(),normal=wire.tangentAt(0))).circle(radius).sweep(wire).val()
R={};C=[];L=[];T=[];S={}
for sign in [1,-1]:
    E=route(sign)
    wire=cq.Wire.assembleEdges(E)
    print(sign,wire.Length(),flush=True)
    R[sign]=tube(wire,2.1)
    S[sign]=tube(wire,4.1)
    for geom,rad in ((R,2.1),(S,4.1)):
        assert geom[sign].isValid() and abs(geom[sign].Volume()/wire.Length()/math.pi-rad**2)<1e-4
    for i,e in enumerate(E):
        name=f'Q_{sign}_{i:02}'
        C+=check(name,tube(cq.Wire.assembleEdges([e]),4.1),band=2)
        L.append([name,e.geomType(),e.Length(),0 if e.geomType()=='LINE'else e.radius(),*e.startPoint().toTuple(),*e.positionAt(.5).toTuple(),*e.endPoint().toTuple()])
    for k,t in refs.items():T.append([k,sign,S[sign].distance(t)])
    print([(k,n,round(g,3),round(v,3))for k,n,g,v in C if k.startswith(f'Q_{sign}_')and g<.6],flush=True)
T.append(['pair',0,S[1].distance(S[-1])])
rows('route','segment type length_mm radius_mm x0 y0 z0 xm ym zm x1 y1 z1',L)
rows('route_near','segment object gap_mm overlap_mm3',C)
rows('margins','reference sign gap_mm',T)
# Inert handling coupon. Shell solid covers suppress access until removed.
P={};yaxis=(0,1,0)
P['socket']=box(15.5,87.5,297,40.5,111.5,338)
mate=box(15.5,87.75,338,40.5,111.75,378)
P['plug']=mate.cut(cyl(36,85,342.5,2.50,31,yaxis))
wall=box(44,113,324,71,115,378).fuse(box(42,90,295,45,113,385),box(45,109,324,49,113,342))
wall=wall.fuse(box(11,87,295,45,112,297),box(11,87,297,14,112,385))
for x in (23,33):wall=wall.cut(cyl(x,99.5,293,4.50,8))
for z in (338,368):
    wall=wall.cut(cyl(62,110,z,2.40,8,yaxis))
    P['seat'+str(z)]=cyl(62,110,z,3.8,2.2,yaxis).fuse(cyl(62,112.2,z,2,8,yaxis))
    P['washer'+str(z)]=cyl(62,112.2,z,4.5,.8,yaxis).cut(cyl(62,111,z,2.15,3,yaxis))
    P['nut'+str(z)]=box(57.5,116.5,z-4.5,66.5,119.5,z+4.5).cut(cyl(62,115,z,2,7,yaxis))
wall=wall.fuse(box(11,113,324,45,119,389),box(11,111,324,14,114,385),box(42,111,324,45,114,385))
# Deeper single-sided pin bushings. No back rail alongside the battery.
wall=wall.fuse(box(22,119,355,32.5,127,375))
wall=wall.cut(box(17,112,332,30,121,344))
slot=box(33,112,342.5,39,122,382.5).fuse(cyl(36,112,342.5,3,10,yaxis),cyl(36,112,382.5,3,10,yaxis))
wall=wall.cut(slot)
pins=[(26,360),(29,369)]
for x,z in pins:wall=wall.cut(cyl(x,84,z,2.65,47,yaxis))
P['cradle']=wall.clean()
A={'raise':box(15.5,87.75,338,40.5,111.75,418),
   'raise_allowance':box(14.95,87.20,338,41.05,112.30,418.55),
   'press':box(20,111.75,337,27,310,342),
   'press_allowance':box(19,111.75,336,28,310,343),
   'lift':box(34.25,90,340.75,37.75,310,384.25),
   'bad_square':box(33.75,89.5,340.25,38.25,310,384.75),
   'lift_allowance':box(33.75,89.5,342.5,38.25,310,382.5).fuse(cyl(36,89.5,342.5,2.25,220.5,yaxis),cyl(36,89.5,382.5,2.25,220.5,yaxis)),
   'glove':box(8,111.5,334,48,310,383)}
for x,z in pins:
    A['pin'+str(x)]=cyl(x,89,z,2,221,yaxis)
    A['pin_bound'+str(x)]=cyl(x,89,z,2.5,221,yaxis)
for z in (338,368):
    A['driver'+str(z)]=cyl(62,-10,z,5,120,yaxis)
# A transverse gauge indexes only the solid inert coupon. Never drill a connector.
pin=cyl(10,99.5,318,2,36,(1,0,0))
pilot=cyl(9,99.5,318,2.4,38,(1,0,0))
P['socket']=P['socket'].cut(pilot)
P['cradle']=wall.cut(pilot)
P['datum']=pin
for x in (23,33):
    P['tail'+str(x)]=cyl(x,99.75,378,2.1,85)
    A['tail_bound'+str(x)]=cyl(x,99.75,378,4.1,125)
A['barrel']=cyl(36,90,342.5,1.75,220,yaxis)
A['barrel_high']=cyl(36,90,382.5,1.75,220,yaxis)
A['barrel_set']=cyl(36,90,375.5,1.75,220,yaxis)
A['barrel_loss']=cyl(36,90,366.5,1.75,220,yaxis)
# Insertion sweeps through chassis and relative to the new subassembly are separate.
body=[];own=[];results=[]
M=P|{'positive':S[1],'negative':S[-1]}
MB={n:bb(t)for n,t in M.items()}
assert len(P['cradle'].Solids())==1
for i,(k,s)in enumerate(P.items()):
    q=check(k,s,band=.8)
    body+=q
    if q:print(k,[(r[1],round(r[2],2),round(r[3],2))for r in q],flush=True)
for i,(k,s)in enumerate(M.items()):
    f=check(k,s,dict(list(M.items())[:i]),MB,band=.5)
    own+=f
    if any(t[3]>.0001 for t in f):print(k,[(q[1],round(q[3],3))for q in f if q[3]>.0001],flush=True)
for k,s in A.items():
    q=check(k,s,band=1)
    blocked=[t[1]for t in q if t[-1]>1e-5]
    body+=q
    remove=['N40']if k.startswith('driver')else ['T8_L1_front_L']
    exc=['plug','tail23','tail33']
    f=check(k,s,M,MB,band=.5,skip=exc)
    own+=f
    results.append([k,' '.join(remove),len(blocked),len(set(blocked)-set(remove)),sum(t[-1]>1e-5 for t in f)])
    print(k,blocked,[(t[1],round(t[3],4))for t in f if t[-1]>1e-5],flush=True)
rows('outer','gauge part gap_mm overlap_mm3',body)
rows('inside','gauge part gap_mm overlap_mm3',own)
rows('tools','gauge first_remove body_hits remaining_body_hits internal_hits',results)
park=[];parked={'pinA':A['pin26'],'pinB':A['pin29']}
for case,dz in [('closed',0),('raised',40),('catch',33),('backup',24)]:
    t=P['plug'].translate((0,0,dz))
    for n,a in parked.items():
        park.append([case,dz,n,t.distance(a),sum(abs(q.Volume())for q in t.intersect(a).Solids())])
    p=A['barrel'].translate((0,0,dz))
    park.append([case,dz,'lift_pin',t.distance(p),sum(abs(q.Volume())for q in t.intersect(p).Solids())])
rows('park','state lift_mm tool gap_mm overlap_mm3',park)
save('station',P|{'positive':R[1],'negative':R[-1]})
save('tools',A)
save('references',refs)
print('station done',flush=True)
# Tolerances assessed independently. Counterexamples are retained.
assert not any(r[-1]>1e-5 for r in C)
assert not any(r[-1]>1e-5 for r in own if r[0] in M)
assert not any(r[-1]>1e-5 for r in body if r[0] in P)
for k,omit,full,rem,intern in results:
    if k not in ('bad_square','glove'):assert not rem and not intern,k
# A bare plug, guided in 1 mm increments. Hold it up independently while each
# keeper is parked. A solid bounding prism is used above to check the full stroke.
J=[]
for i in range(41):
    q=P['plug'].translate((0,0,i));tool=A['barrel'].translate((0,0,i))
    J.append([i,q.distance(P['cradle']),tool.distance(q),tool.distance(P['cradle']),
              i>=33,i>=24])
assert all(min(q[1:4])>.001 for q in J)
rows('stroke','rise_mm plug_wall tool_plug tool_wall upper_pin_space lower_pin_space',J)
# Separate S41 frame blank check only if supplied. No powered parts belong there.
# Use a common longitudinal centre and the same low seating plane as S39.
PACKS={};DATA=[];hits=[]
for n,l,w,h in [('N40',300,171,144),('N50',298,206,145),('N60',313,247,148)]:
    for orient,W,H in [('flat',w,h),('side',h,w)]:
        if orient=='side'and n=='N40':continue
        for pad in (0,3):
            k=f'{n}_{orient}_{pad}'
            q=box(39-l/2-pad,-W/2-pad,244,39+l/2+pad,W/2+pad,244+H+pad)
            pairs=check(k,q,skip=['N40'],band=.01)
            hits.extend(pairs)
            A=[p for p in pairs if p[-1]>1e-6]
            DATA.append([k,l+pad*2,W+pad*2,H+pad,len(A),sum(r[-1]for r in A)])
            print(k,len(A),[r[1]for r in A][:3],flush=True)
            PACKS[k]=q
rows('packs','case length_mm width_mm height_mm conflicts sum_pair_volumes_mm3',DATA)
rows('pack_near','case object gap_mm overlap_mm3',hits)
assert DATA[0][4]==0
