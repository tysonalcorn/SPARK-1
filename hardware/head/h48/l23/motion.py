"""External rotation screen. Rigid components only, no safety rating."""
from neck import *
D=unpack('joint'); B=unpack('bench')
r={m['id']:m['group'] for m in csv.DictReader(open('L21-mass.csv'))}
mr={k['id']:k['scope']for k in csv.DictReader(open('mass.csv'))}
upper={k:q for k,q in D.items() if r.get(k)=='upper' or k=='crown' or k.startswith('split')}
F={k:q for k,q in D.items()if k not in mr or mr[k]=='body posts'}
def test(a,k,q):
    v=vol(q)
    if v>.0001:print('conflict',a,k,v)
    tests.append(dict(test=a,id=k,volume=v,release=0))
tests=[]
g=cz(0,0,977,1225,204)
for k,q in upper.items():
    x,y,z,X,Y,Z=bb(q)
    if math.hypot(max(abs(x),abs(X)),max(abs(y),abs(Y)))>204:test('R204',k,q.cut(g))
for k,q in F.items():
    if bb(q)[5]>=977:test('R209',k,q.intersect(cz(0,0,977,1225,209)))
save('yaw-edge',tests)
# Exact cylinder radii for protruding bolt heads. The lip is R133.2 to 137.2 at its crest.
lip=[];flat=980.7
for k,v in upper.items():
    x,y,z,X,Y,Z=bb(v)
    if k.startswith('split') or z>=flat-1e-4:continue
    cx0=(x+X)/2;cy0=(y+Y)/2;a=math.hypot(cx0,cy0)
    rad=max(X-x,Y-y)/2
    assert abs((X-x)-(Y-y))<1e-4 and .5<rad<3,(k,bb(v))
    # Bound the whole shank and head by their enclosing cylinder.
    gap=max(a-rad-137.2,133.2-a-rad)
    lip.append(dict(id=k,minz=z,R=a,r=rad,radial=gap,release=0))
save('lip',lip)
gap=min(x['radial']for x in lip)
print('upper',len(upper),'below crown',len(lip),gap)
rows=[]
for i,a in enumerate(list(range(0,1441,2))+list(range(1440,-1441,-2))+list(range(-1440,1,2))):
    d=math.radians((a+22.5)%45-22.5)
    clearance=math.sqrt(23**2+51.5**2-2*23*51.5*math.cos(d))-3.55-2.84
    rows.append(dict(index=i,yaw=a,rim_mm=gap,flat=flat-978.4,hub=45.5-42,bolts=clearance,release=0))
save('turns',rows)
rows=[]
for radial,axial in [(0,0),(.3,.4),(.6,.8),(1.5,1.5),(2.2,2.5)]:
    for error in [0,.15,.35,.5]:
        # two adjacent prints with independent error, including both ends
        rows.append(dict(relative_radial_mm=radial,axial=axial,sector_error=error,rim=gap-radial,flat=flat-978.4-axial,
           lap_clearance=.4-2*error,throat_min=117.5*math.radians(.25)-2*error,throat_max=149.5*math.radians(.25)+2*error,
           guaranteed_lap_width=117.5*math.radians(4)-2*error,retract_top=977.7-(978.4-1.1)-axial,retract_lead=894-1.1-892.5-axial,release=0))
save('stack',rows)
p=(137,0,1054.7)
eye={k:q for k,q in B.items() if k.startswith(('H9_GV_','H9_IR_')) and not k.startswith(('H9_GV_EL_','H9_GV_AZ_','H9_GV_elevation_frame','H9_IR_lip','H9_IR_cheek_bar'))}
shield={k:q for k,q in B.items() if k.startswith(('H9_IR_lip','H9_GL_'))}
o=[]
for yaw,tilt in product([-10,0,10],repeat=2):
    t=lambda q:q.rotate(p,(137,1,1054.7),-tilt).rotate(p,(137,0,1055.7),yaw)
    for k,v in shield.items():
        narrow=0;hits=[]
        for j,s in eye.items():
            q=t(s)
            if not overlap(bb(v),bb(q)):continue
            narrow+=1
            h=vol(q.intersect(v))
            if h>1e-5:hits.append((j,round(h,6)))
        o.append(dict(yaw=yaw,tilt=tilt,part=k,moving=len(eye),tested=narrow,hits=len(hits),detail=str(hits),release=0))
        if hits:print('eye',yaw,tilt,k,hits[:2])
save('eye',o)
print('eye',len(o),sum(r['tested']for r in o),sum(r['hits']for r in o))
