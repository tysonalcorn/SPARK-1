"""End-fit and static comparisons only. No CAD edits or hardware operations."""
from shared import *
from math import pi,hypot,sqrt,acos
def rows(k):
    p=B/(k+'.csv')
    pin(p,checklist['validation/'+p.name])
    return read(p)
def record(name,r):
    out('upper-'+name,[{k:round(t,5)if isinstance(t,float)else t for k,t in x.items()} for x in r])
b={k:txtb(r)for k,r in ref.items()}
assert len(b)==2033
def xyz(k):
    x,y,z,X,Y,Z=b[k];return ((x+X)/2,(y+Y)/2,(z+Z)/2)
keys=[k for k in b if k.startswith(('U24_','J25_'))and k.endswith('_shoulder') and xyz(k)[2]in (315,610)]
clamps=[k for k in b if k.startswith('U24_')and '_M5x8_'in k]
assert len(keys)==8 and len(clamps)==26
for k in keys:
    x,y,z=xyz(k);assert abs(x)==62 and abs(y)==125
    assert k[:-8]+'nut'in b and k[:-8]+'washer'in b
for k in clamps:
    x,y,z=xyz(k);assert abs(x)==(62 if y>0 else 72)and k.replace('_M5x8_','_14122_')in b
for side in (1,-1):
    for sign in (1,-1):
        zset={z for x,y,z in map(xyz,clamps) if sign*x>0 and side*y>0}
        assert zset=={275,395,465,551,663,750}|({819}if side>0 else set())
        assert {z for x,y,z in map(xyz,keys) if sign*x>0 and side*y>0}=={315,610}
face=[r for r in rows('face')if r['frame']=='S30']
bounds=[r for r in rows('bounds')if r['group']=='post']
limits=[]
for loss in ['none','L0','L1','R0','R1']:
    v=[r for r in bounds if r['loss']==loss]
    f=[r for r in face if r['loss']==loss]
    a=max(v,key=lambda r:float(r['factored_T']))
    c=max(f,key=lambda r:float(r['uplift_N']))if f else {}
    limits.append(dict(absent=loss,Z147_T_N=a['factored_T'],survivor=a['location'],
        Z147_C_N=max(float(r['factored_C'])for r in v),V_N=max(float(r['factored_V'])for r in v),
        Z208_T_N=c.get('uplift_N','not sampled'),Z208_survivor=c.get('station',''),shifted=c.get('shift',''),dx=c.get('dx','')))
record('stations',limits)
def slotarea(R):
    a=2.63
    return 2*(R*R*acos(a/R)-a*sqrt(R*R-a*a))
t=6.35;floor=t-3.35;H=5900;span=295
first_key=max(float(r['axial_N']) for r in read(D/'positions.csv') if r['Z']=='315')
check=[];sections=[]
for side,w,B,I in [('L',144,159.1,6826),('R',162,275.,12133)]:
    lo=b['U24_web_'+side]
    assert lo[3]-lo[0]==w and abs(lo[4]-lo[1])==3
    for F in [first_key,8371.8513,9500]:
        net=w*t-2*(floor*6.1+(t-floor)*11)
        seat=slotarea(5)-slotarea(3.05)if side=='L'else pi/4*(100-6.1**2)
        u=F*124/span
        sections.append(dict(side=side,axial_N=F,gross_kg=w*t*(lo[5]-lo[2])*2.7e-6,
          net_keys_mm2=net,net_axial_MPa=F/net,net_shear_MPa=H/net,
          weak_strip_295_MPa=6*(H*124/4)/(295*t*t),weak_strip_60_MPa=6*(H*124/4)/(60*t*t),
          tier_couple_N=u,post_axial_ecc_MPa=F/B+F*11.5*10/I,
          washer_net_mm2=seat,washer_half_MPa=H/2/seat,washer_one_MPa=H/seat,
          one_tier_local_5mm_toe_N=H+F*11.5/5,
          opposing_tier_max_N=H/2+F*11.5/span))
        for mode,d,count in [('shoulder',6,2),('slot_through_limit',5,7 if side=='L'else 6)]:
            wall,start=(1.565,6.34)if side=='L'or d==5 else (4.56,0.)
            e=floor/2+start+wall/2
            pitch=20-2*start-wall
            for n in sorted({count,count-1,1},reverse=True):
                for case,h in [('Z',0),('XZ',H)]:
                    q=hypot(F,h)/n
                    near=q*(1+e/pitch)
                    normal=H/n if not h else 0.
                    bend=q*e/(pi*d**3/32)
                    tau=q/(pi*d*d/4)
                    check.append(dict(side=side,axial_N=F,path=mode,n=n,load=case,Q_N=q,
                      plate_projected_MPa=q/(floor*d),pin_shear_MPa=tau,pin_bend_MPa=bend,
                      pin_VM_MPa=hypot(bend,sqrt(3)*tau),Z_land_MPa=near/(wall*d)if not h else '',
                      thread_MPa=normal/14.2 if not h else '',X_edge_MPa=h/n/(2*floor*((w/2-(62 if d==6 or side=='L'else 72))-(6.1 if d==6 else 5.4)/2))if h else ''))
record('section',sections);record('joint',check)
print(len(keys),'keys',len(clamps),'clamps',len(check),'sensitivity cases')
