"""Cross-check independent routing times and mission arithmetic. No motion commands."""
import csv
import sys
import hashlib
from math import sqrt,pi
from pathlib import Path
if not __debug__:raise RuntimeError("Assertions required")
out,g,h,ee=map(Path,sys.argv[1:])
def check(p,s):
    assert hashlib.sha256(p.read_bytes()).hexdigest()==s,p
def read(p):return list(csv.DictReader(p.read_text().splitlines()))
def save(name,rows):
    with (out/(name+'.csv')).open('w',newline='')as f:
        w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows({k:round(v,6) if isinstance(v,float)else v for k,v in r.items()}for r in rows)
check(ee/'survey.py','6e94f9db4d7eb945e8447977422cbd5bfa9b631737cf3bc96778af73bd1f7ce6')
check(ee/'integrated.csv','29ac488730c69337c7ded492d482db7279709d00f9aa54c659ebfff60c52a293')
check(h/'timing.csv','cee4fb1ce1cde13ea57740181a691de80de59d98b43aae9273dab5e7b113efa4')
check(h/'reach.csv','70bf738215f1dc7924721f48227e629bcdc2e7aa56ffcbd4e7217484b41b0dea')
sys.path.insert(0,str(ee.resolve()))
from survey import outing
timing=next(r for r in read(h/'timing.csv') if r['speed_mm_s']=='60' and r['turn_deg_s']=='10')
route=float(timing['lower_after_stow_s'])
cross=float(timing['crossing_reservation_s'])
proj=read(g/'mission.csv')
rows=[r for r in read(ee/'integrated.csv') if r['kind']=='cassette'and r['duty']=='onestart'and float(r['aux_W'])>6]
assert len(rows)==48
delta=float(read(out/'delta.csv')[0]['net_add_kg'])
energy=[]
tires=[]
for r in rows:
    idx=int(r['G35_row0'])
    m=float(r['kg'])+delta
    ref=proj[idx]
    assert abs(float(ref['kg'])-float(r['original_kg']))<1e-5
    for plus in [0.,4.]:
        mass=m+plus
        # Include an additional adverse 2.016 kg at 120 mm lateral eccentricity
        # in the load split. Alternative wheels assumed symmetric as a pair.
        y=(abs(float(ref['y']))*float(ref['kg'])+float(r['add_kg'])*120+delta*60)/mass
        for a in [.5,.7,.9]:
            N=9.80665*mass*a*(1+y/(a*244+(1-a)*171))/2
            for lip in [0,3,6.35]:
                R=.060
                b=R-lip/1000
                arm=sqrt(R*R-b*b)
                need=1.5*N*(arm+.055*R)
                tires.append(dict(idx=idx,pair_increment=plus,mass=mass,share=a,rise=lip,N=N,
                     drive_W=85*mass/64.33761744,heavy_Nm=need,margin_Nm=16-need,
                     bracket_moment_Nm=N*.109,mu=(arm+.055*b)/(b-.055*arm),
                     rpm=60*.060/(2*pi*R),release=0))
        for name,n,l,j,d,t in [('regularA',12,1,2,0,0),('regularB',12,2,1,0,0),
                            ('delayA',8,0,2,0,0),('delayBC',8,2,2,0,0),('delayBC30_export',8,2,2,30,60)]:
            reg=name.startswith('regular')
            a,w,tm,gb,p=outing(n,l,j,mass,not reg,True,10 if reg else 30,True,
                              transfer=t,extra_wait=d,aux=1.3/.85+5,scanners=2)
            roll=next(v[5] for v in a if v[3]=='roll')
            count=2*(n+j)
            # Additional time only. No double count if full routes already
            # covered by the existing trip. The all-doors case is a stress test.
            for label,add in [('included',0),('one return',2*route),
                              ('all crossings',cross*count),('all routes',route*count)]:
                need=w+add*roll/3600
                energy.append(dict(idx=idx,plus=plus,profile=name,assumption=label,minutes=tm+add/60,
                                extra_seconds=add,kg=mass,drive_W=p,Wh=need,remaining_Wh=432-need,
                                max_extra_roll_s=(432-w)*3600/roll,release=0))
save('mission',energy)
save('steps',tires)
def report(source,keys,field,filename):
    tab={}
    for r in source:tab.setdefault(tuple(r[k]for k in keys),[]).append(r[field])
    save(filename,[dict(zip(keys,k))|dict(n=len(v),low=min(v),high=max(v),negative=sum(x<0 for x in v),release=0) for k,v in tab.items()])
report(energy,['plus','profile','assumption'],'remaining_Wh','schedule')
report(tires,['pair_increment','share','rise'],'margin_Nm','wheel')
# Compare the existing staged fingertip path against vertical battery
# and empty tray-pan limits only. New upper sensing needs its own checks.
reach=read(h/'reach.csv')
assert len(reach)==296
groups=[]
for z in sorted(set(r['z']for r in reach)):
    rs=[r for r in reach if r['z']==z]
    groups.append(dict(face=z,n=len(rs),min_wall=min(float(r['wall_gap'])for r in rs),
                   above_pan=min(float(r['lowest_z'])for r in rs)-480,
                   above_service=min(float(r['lowest_z'])for r in rs)-403,
                   final_x=float(rs[-1]['moving_max_x']),release=0))
save('reach_bounds',groups)
