"""Independent statics, energy and assembly trade screen. No robot controls."""
from pathlib import Path
import csv,math,sys,hashlib
from math import hypot,sqrt
from itertools import product,combinations
import numpy as np
D=Path(__file__).resolve().parent/'results'
R=Path(sys.argv[1])/'studies'
def data(f):
    with f.open()as fp:return list(csv.DictReader(fp))
def save(k,rows):
    with (D/(k+'.csv')).open('w')as f:
        w=csv.DictWriter(f,list(rows[0])+['release'],lineterminator='\n')
        w.writeheader()
        for r in rows:w.writerow({i:round(float(v),7) if isinstance(v,(float,np.floating))else v for i,v in r.items()}|{'release':0})
# S33 allocated mass is a *substitution budget*. Carry the old wheel pair allowance in place
# of the missing new module mass. Never convert wheel envelope volume to mass.
s=R/'s33/results'
p=R/'g35/results/changes.csv'
assert hashlib.sha256(p.read_bytes()).hexdigest()=='9836be3b1ed63823a58e5bdf8c373a0d6c6653fe97872e68eeedcc8b493477b7'
idx={q['id']:q for q in data(s/'parts.csv')}
changes=data(D/'hardware.csv')
items=[]
def rec(k,kg,v,src):
    items.append(dict(item=k,kg=kg,x=v[0],y=v[1],z=v[2],reason=src))
for k,r in idx.items():
    if k.startswith(('arch','gate','runner','liner','fork_','wheelbolt_'))or k in ('tie-1','tie1','A60_case'):
        rec(k,-float(r['kg']),list(map(float,r['centroid_mm'].split())),'S33 retired')
for r in changes:
    k=r['id']
    if not k.startswith('rib-'):
        rec(k,float(r['kg']),list(map(float,r['center'].split())),'installed proxy'if k!='N40_keepout'else 'clearance volume only')
# Do not subtract small removed fasteners or the cutouts in the two lower ribs.
for r in data(p):
    if r['part'].startswith(('T9_','J24_','T8_')):
        b=np.array(r['bb_mm'].split(),float)
        dm=float(r['delta_g'])
        if r['part']=='T8_L1_leaf':dm-=float(r['mass_g'])
        rec(r['part'],dm/1000,(b[:3]+b[3:])/2,'G35 change at bbox center, leaf credit only')
for sign in (-1,1):
    rec('G37 yoke '+str(sign),.488507+.008303*5,(-8,sign*165,105),'incl 5 M6 per side, proxy location')
rec('L10 bridge allowance',.184,(155,0,600),'assigned no head relief')
rec('F12 and stay change',.26379171+.006554,(0,0,765),'added provision, never add a second head')
save('changes',items)
dm=sum(i['kg']for i in items)
def vec(c):return np.array(c.split(),float)
moment=sum(np.array([i['x'],i['y'],i['z']])*i['kg']for i in items)
masses=[]
for j,r in enumerate(data(s/'mass.csv')):
    if r['case_out']!='0':continue
    for kg in (0,4,8):
        base=float(r['kg'])
        m=base+dm+kg
        xyz=(base*vec(r['cg'])+moment+np.array([50,-120,500])*kg)/m
        masses.append(dict(S33_index_0=j,baseline_kg=base,net_kg=dm,extra_kg=kg,comparison_kg=m,
                           x_mm=xyz[0],y_mm=xyz[1],z_mm=xyz[2],real_wheels_restraints_kg='TBD'))
save('mass',masses)
print('delta',dm,'mass',len(masses),[(k,min(r[k]for r in masses),max(r[k]for r in masses))for k in ('comparison_kg','x_mm','y_mm','z_mm')])
# External reactions under one inactive station. The center rear bay is intentionally empty.
g=9.80665
corners=list(product((-1,1),repeat=2))
support=[]
for miss,x,y,case in product(range(4),(-30,30),(-50,50),['3g','1g++','1g+-','1g-+','1g--']):
    left=[c for j,c in enumerate(corners)if j!=miss]
    W=110*g*(3 if case=='3g'else 1)
    S=[W,W*x,W*y]
    if case!='3g':
        for j,d in enumerate(case[-2:]):S[1+j]+=100000 if d=='+'else -100000
    sol=[]
    for sign in product((-1,1),repeat=3):
        pairs=[((56 if a>0 else -72),121.5*b)if c>0 else(47.5*a,105*b) for (a,b),c in zip(left,sign)]
        f=np.linalg.solve(np.array([[1,*p]for p in pairs]).T,S)
        if min(f*np.array(sign))>=-1e-6:sol.append(f)
    assert len(sol)==1
    F=sol[0]
    support.append(dict(inactive=miss,case=case,mass_kg=110,x_mm=x,y_mm=y,
                     force_N=' '.join(f'{v:.2f}'for v in F),compression_N=max(F),uplift_N=max(-min(F),0)))
save('support',support)
P=max(r['compression_N']for r in support)
U=max(r['uplift_N']for r in support)
# Unit strip screening, units N, mm. Includes one missing top bridge and one-valley load.
bends=[]
for k,F,L,w,t,lever in [('hook',U,9.5,12,8,1),('hook root incl 1 mm offset',U,10.5,12,8,1),
   ('metal tie conservative end moment',U,12,36,16,1),('top bridge center load',11.1*3*g,189,25.4,6.35,.25),
   ('overhung deck strip',11.1*3*g,127,172,6.35,1),('full width end angle',11.1*3*g,21,114,3.175,1),
   ('lost narrow contact',11.1*3*g,21,14,3.175,1),('side column point load',11.1*3*g,153.65,12.7,12.7,.25)]:
    I=w*t**3/12 if 'column'not in k else math.pi*(12.7**4-6.6**4)/64
    E=200000 if 'hook'in k else 69000
    stress=F*lever*L*t/(2*I)
    disp=F*L**3/((3 if lever==1 else 48)*E*I)
    bends.append(dict(member=k,load_N=F,peak_M_Nmm=F*lever*L,w=w,t=t,I=I,MPa=stress,deflect_mm=disp,
                      minimum_yield_2x_MPa=2*stress))
save('strip',bends)
print('station peaks',P,U,P/162,U/84,'strips',[(b['member'],round(b['MPa'],2),round(b['deflect_mm'],2))for b in bends])
# Paired traction vs worst single gear demand and lower-brake line loss. No rating credit.
ratio=7360/247
kt=.167*ratio*.85
cap=min(34,7.6*kt)
wheels=[]
for m,y,f in product((75,90,100,110),(0,35,50,80),(.55,.7,.9)):
    R=.07; lip=.00635
    arm=sqrt(R*R-(R-lip)**2)
    W=m*g
    H=W*(f+y/238)/2
    L=f*W-H
    A=1.5*(H*arm+.055*W*R)
    Dstop=m*(.3+.02*g)+22.2
    c=.055*W/L
    tr=(arm+c*(R-lip))/(R-lip-c*arm)
    Fh,Fl=[1.5*z*(arm+.055*R/f)for z in (H,L)]
    mech=(Fh+Fl)*.06/(R-lip)/(.85*.90)
    loss=3*((Fh/kt)**2+(Fl/kt)**2)
    wheels.append(dict(kg=m,y=y,axle=f,H_N=H,L_N=L,high_all_drag_Nm=A,torque_margin_Nm=cap-A,weak_all_drag_mu=tr,
        longitudinal_margin_N=.35*L-Dstop,yaw_unopposed_Nm=Dstop*(.238+y/1000)+22.2*.31,
        wheel_hold_Nm=.07*Dstop,W020=mech+.20*loss,W040=mech+.40*loss))
save('wheels',wheels)
print('torque',cap)
for r in wheels:
    if r['kg']==110 and r['y']in(50,80)and r['axle']==.7:print(r)
# EE36 efficient / high allocation. Reconstruct a stress mission with one pack.
rate=(848*480*4*15+2*5000*16+20000)*1.15
travel=(4701.852+25)/60
flat=730/60
profiles=[];sweep=[]
for kind,gtime,rail,trans in [('target',10,150,False),('slow restart',30,220,False),('high duty',30,220,True)]:
    m=100.3837493+11.1-5.3+.26379171-.169644
    u=132.058824 if trans else 70.647059
    branch=(u+(57.85 if trans else 55)+34)/.9+12
    # Extra adverse assumption versus EE36. All overturning reaction assigned to the powered wheels.
    rateW=next(r for r in wheels if r['kg']==110 and r['y']==50 and r['axle']==.9)
    levels={'boot':150,'wait':u/.90,'camera':(u+20)/.90,'powerdown':60,'export':60,'restart':rail,
        'roll':branch+(85*m/64.33761744 if trans else 30*m/100.3837493),
        'turn':branch+(150 if trans else 80*m/100.3837493),
        'lip':branch+rateW['W040'if trans else'W020']+20,
        'arm':(u+14)/.90+117.888589}
    for delay in (False,True):
        gaps=6 if delay else 3
        passes=2*(24+gaps)
        active=1 if trans else .4
        book=[('power up',180,'boot'),('localization',300,'wait'),('corridor',24*60,'roll'),
          ('door contact',passes*30,'arm'),('door hold time',passes*5,'wait'),
          ('door passage',passes*(travel-2),'roll'),('door lip',passes*2,'lip'),('turn',passes*18,'turn'),
          ('room move',24*150*active,'roll'),('room stationary',24*150*(1-active),'camera'),('processing',24*60,'wait'),
          ('elevator approach',6*(60-flat),'roll'),('car travel across sill',6*(flat-2),'roll'),('elevator lip',12,'lip'),
          ('buttons',120,'arm'),('ride and wait',3*(360 if delay else 120),'wait'),
          ('revisit move',gaps*180*active,'roll'),('revisit stationary',gaps*180*(1-active),'camera'),
          ('restart',(passes+6+24+gaps+3)*gtime,'restart'),('unplanned wait',1800*delay,'wait'),
          ('return',480,'roll'),('review',300,'wait'),('local approved export',rate*(24*210+gaps*180)/60e6,'export'),
          ('isolate',120,'powerdown')]
        energy=0
        for k,t,l in book:
            W=levels[l]
            i=2*W/(42+sqrt(42**2-4*.35*W))
            energy+=42*i*t/3600
            profiles.append(dict(profile=kind,delayed=int(delay),step=k,seconds=t,load=l,regulated_W=W,
                        A=i,terminal_V=42-i*.35,Wh=42*i*t/3600,cumulative=energy))
        sweep.append(dict(profile=kind,delayed=int(delay),min=sum(t for k,t,l in book)/60,Wh=energy,
                         dispatch_Wh=1152,protected_Wh=288,margin_Wh=1152-energy,required_Wh=energy/.60))
save('mission',profiles);save('energy',sweep)
print('energy',[(r['profile'],r['delayed'],round(r['Wh'],2))for r in sweep])
