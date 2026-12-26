"""Independent K55 receiver challenge. mm, N, J, MPa. No machine control."""
from csv import DictReader
from pathlib import Path
from math import sqrt,hypot,pi
from sys import argv
root=Path(argv[2]) if len(argv)>2 else Path('../G55/studies/g55')
def read(name):
    with (root/(name+'.csv')).open() as f: return list(DictReader(f))
dims={r['id']:list(map(float,r['bounds'].split())) for r in read('results/receiver')}
bar,fill,bolt=[dims['K55_'+k] for k in ('bar','L_crush','L1_bolt')]
print('fill vertical gap, X67 bore flat rim mm', round(bar[5]-bar[2]-6.35-fill[5]+fill[2],4)+0.,
      round(fill[3]-2.5-(bolt[3]+bolt[0])/2-4.5,4))
joint={float(r['mm']):r for r in read('results/joint_summary') if r['fault']=='arm_and_centres'}
P=float(joint[2]['N'])
# Rigid transverse statics plus piecewise complementary bending and shear energy.
# Positive station mirrored toward loaded side. Four reactions, two redundants.
taps=(-87,-72,72,87)
cuts=sorted(set(taps+(169,221)+tuple(i+s*4.5 for i in taps for s in [-1,1])+
                tuple(i+s*8.1 for i in (169,221) for s in [-1,1])))
E=68900
kb=205000*36.6/115
def unit(p,a,b):
    return [(p*(87-198)-159*a-15*b)/174,a,b,(p*(87+198)-15*a-159*b)/174,-23*p/52,-29*p/52]
def product(f,g,k):
    energy=sum(i*j/k for i,j in zip(f[:4],g[:4]))
    for a,b in zip(cuts,cuts[1:]):
        c=(a+b)/2
        hole=9 if min(abs(c-y) for y in taps)<4.5 else 16.2 if abs(c-169)<8.1 or abs(c-221)<8.1 else 0
        I=(38.1**4-31.75**4-hole*(38.1**3-31.75**3))/12
        def section(q):
            terms=[(y,F) for y,F in zip(taps+(169,221),q) if y<c]
            return sum(F for y,F in terms),sum(F*(c-y) for y,F in terms)
        v,m=section(f)
        w,n=section(g)
        energy+=(b-a)*((m*n+v*w*(b-a)**2/12)/(E*I)+v*w*2.66/(E*2*31.75*3.175))
    return energy
def solve(kc):
    k=kb+kc
    h,a,b=unit(1,0,0),unit(0,1,0),unit(0,0,1)
    r,s,t,u,v=[product(i,j,k) for i,j in ((a,a),(a,b),(b,b),(h,a),(h,b))]
    sol=unit(1,(s*v-u*t)/(r*t-s*s),(s*u-r*v)/(r*t-s*s))
    assert max(abs(product(sol,i,k)) for i in (a,b))<1e-11
    tension=11660-kb*min(sol[:4])*P/k
    assert 11660-kb*max(sol[:4])*P/k>0 and 11660+kc*min(sol[:4])*P/k>0
    return product(sol,sol,k),11660+1.5*(tension-11660)
# Rebuild one inherited severity point used to size the K55 bar.
r=next(r for r in DictReader((Path(argv[1])/'studies/r57/S52/studies/s52/out/Q_mass.csv').open()) if r['pose']=='margin' and float(r['per_drive'])==6 and float(r['extra'])==2)
W,x,y,z=[float(r[k]) for k in ('kg','x','y','z')]
W*=9.80665
x-=24
y-=24+.05*z
def lever(s):
    return (236-y+z*s/434)/434
def reserve(s):
    return (434*(x+202)-260*(236-y+z*s/434))/hypot(434,260)
force=W*lever(6)
drop=W*6*(lever(3)-.05*z/434)/1000
print('legacy arm+centres loss static N, gravity J, edge reserve at 6/8/14 mm total drop',*[round(i,5) for i in (force,drop,reserve(6),reserve(8),reserve(14))])
print('extra drop until contact lost mm',round(434/z*((x+202)*434/260-236+y)-6,4))
for d,r in joint.items():
    assert abs(2*force+2000*drop/d-float(r['N']))<.0001
Z=(38.1**4-31.75**4-9*(38.1**3-31.75**3))/(12*19.05)
assert abs(P*111/Z-float(joint[2]['bend_max_MPa']))<1e-6
print('2 mm load N and outer drilled section MPa',round(P,2),round(P*111/Z,2))
B=[]
for kc in (90000,210000,600000):
    f,T=solve(kc); B.append(T)
    dynamic=force+sqrt(force**2+2000*drop/f)
    print('seat N/mm, factored bolt N, weighted stroke mm, beam-only linear peak N, bend MPa',
          kc,*[round(i,4) for i in (T,P*f,dynamic,dynamic*111/Z)])
assert abs(max(B)-float(joint[2]['intact_N']))<.0001

# Full placed B30 + K55 + R55, both arm-side primary contacts absent. No arm force or CG shift.
source=next(r for r in DictReader(Path('../EE55/hardware/electrical/ee55/tables/mass.csv').open()) if r['pack']=='B30' and r['case']=='placed'
            and r['pose']=='park_test' and float(r['unit'])==5 and float(r['extra'])==0)
pieces=[source]+read('results/mass_change')+read('results/rocker_mass')
mass=sum(float(q['kg']) for q in pieces)
x,y,z=[sum(float(q['kg'])*float(q[i]) for q in pieces)/mass for i in 'xyz']
print('B30 placed kg, CG mm',*[round(i,4) for i in (mass,x,y,z)])
# Three fixed reactions define the drop plane under both unbraked center catches and right bridge.
# The free rear wheel axle reacts at +236 relative to a -34 pivot.
sx=(1.5-3.5)/388
sy=(182*sx-58*sx+5-1.5)/(-198+5)
def sink(X,Y):return 1.5+sx*(X-182)+sy*(Y+5)
v=sink(-202,236)
print('FL air gap, BL movement at tread, keeper travel used vs 1.55 mm',
      *[round(i,4) for i in (-sink(176,236),v,abs(v)*76/270)])
assert sink(176,236)<0 and sink(58,198)<5 and abs(v)*76/270<1.55
grade=.02
N=mass*9.80665/hypot(1,grade)
M=sum(float(t['kg'])*(float(t['y'])+34)for t in read('results/moving'))
for skew in [-2000,0,2000]:
    rear=(M*9.80665/hypot(1,grade)+skew)/270
    # Solve vertical force, roll and pitch moments assuming the target hold force is available.
    side=(241*rear-N*(y+sy*z+5))/193
    front=(N*(x+(sx+grade)*z+206)-4*rear-264*side)/388
    heel=N-side-front-rear
    assert min(side,front,heel,rear)>0 and .60*rear < grade*N
    print('pivot Nmm; BL bridge front heel N; grip N vs grade N',
          skew,*[round(i,3) for i in (rear,side,front,heel,.6*rear,grade*N)])
print('minimum favorable pivot moment Nm for scalar grade only',
      round((270*grade*N/.6-M*9.80665/hypot(1,grade))/1000,3))
# Separate compound loss with center catches absent, +1 mm recess, adverse dx/dy and lateral 0.05g.
def fl_load(up):
    slope=-up/378
    roll=(-118*slope-6)/434
    X=x-24+slope*z
    Y=y-24+(roll-.05)*z
    return mass*9.80665*((X+202)-260*(236-Y)/434)/378
limit=270*(1.55/76)*sqrt(1-(1.55/152)**2)
cut=fl_load(0)/(fl_load(0)-fl_load(1))
assert 0<cut<limit
print('FL demand N locked vs full keeper travel, unload and keeper limits mm',
      *[round(i,4) for i in (fl_load(0),fl_load(limit),cut,limit)])


for a in read('results/impact'):
 if a['fault']=='arm_and_centres'and a['stroke']=='2'and a['contact']=='side':
  W0,E0=float(a['F_static']),float(a['E_J'])
  assert abs(float(a['F_peak'])-(2*W0+1000*E0))<.0001
  for kc in [90000,600000]:
   f,T=solve(kc)
   F=W0+sqrt(W0**2+2000*E0/f)
   print(a['case'],'arm and centers with articulated axle, trial and elastic N, elastic MPa, 65% preload fallback N at assumed 2 mm',*[round(i,4)for i in (float(a['F_peak']),F,F*111/Z,21200*.65+1.5*float(a['F_peak'])*126/144)])


