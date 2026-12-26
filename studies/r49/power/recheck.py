"""Offline R49 independent study. Run python power/recheck.py with original ZIPs in inputs/."""
from pathlib import Path
import csv, hashlib, io, math, zipfile

src = Path(__file__).resolve().parents[1] / 'inputs'
def load(name, digest):
    raw = (src / ('SPARK-1-EE46-' + name + '.zip')).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == digest
    return zipfile.ZipFile(io.BytesIO(raw))

review = load('review','b8b26bab458fc028f82e3b27d27b244fb20979f540132eec37e2b8e796cb25ae')
inputs = load('inputs','1bc1e25a1f115f00b5fe2d4f2fab4088db630c99d20f3a9431ee4a3d27f211f2')
def table(name, z=review):
    path = ('snap/' if z is inputs else 'hardware/electrical/ee46/tables/') + name + '.csv'
    return list(csv.DictReader(io.StringIO(z.read(path).decode())))
for pin in table('pins'):
    assert hashlib.sha256(inputs.read('snap/'+pin['name'])).hexdigest() == pin['sha256']
print('Exact EE46 review and inputs. Input pins:',len(table('pins')))

# Independently partition phase loads and solve I*(E-0.2-0.15I)=P by bisection.
def current(P,E):
    lo,hi = 0,40
    for _ in range(50):
        I = (lo+hi)/2
        if I*(E-.2-.15*I)>P: hi=I
        else: lo=I
    return I

def hours(k,t,route,n,j):
    if route.startswith('mixed'):
        h=int(route[-1])
        hourly={'interroom':900,'moving scan':600,'localize':180,'quality check':240,
                'door contact':120,'door path':240,'pivot':120,'restart':180,'button':60,
                'retreat':180,'hold':780}
        total={'start':180,'isolate':120,'authorized export':300,'hold':-600}.get(k,0)+h*hourly.get(k,0)
        return total*t/sum(float(a['sec']) for a in phase if a['phase']==k)/3600
    def count(m): return (m*j)//n-(m*(j-1))//n
    if k in ('car path','car approach','button','car sill','ride and wait'): sec=t*count(3)/3
    elif k=='restart': sec=30*count(111)+120*(j>1)
    elif k in ('review','authorized export') or (k=='hold' and route=='late'): sec=t*(j==n)
    elif k in ('retreat','localize','start','isolate'): sec=t
    else: sec=t/n+int(j>1)*{'interroom':480,'quality check':120}.get(k,0)
    return sec/3600

actual = {}
for row in table('updated_duty'):
    if row['yaw'] != 'future': continue
    p,k,n,j = row['profile'],row['route'],int(row['legs']),int(row['leg'])
    hot = p=='stress'
    phase=[a for a in table('phase',inputs) if a['profile']==p and a['hold']=='future' and a['separate']=='0']
    assert len(phase)==30
    M=[0.0]*4
    for a in phase:
        stage=a['phase']
        dt=hours(stage,float(a['sec']),k,n,j)
        traction=50 if hot else 28
        if stage in ('review','isolate','authorized export'): traction=10
        if stage in ('car sill','door sill'): traction=420 if hot else 320
        if stage=='restart': traction=280 if hot else 160
        if stage in ('interroom','moving scan','moving revisit','door path','car approach','car path','pivot','detour','retreat'):
            traction=145 if hot else 85
        top=sum(float(a[c]) for c in ('B5_in','HC_in','AM_in'))+(10 if hot else 5)
        for i,v in enumerate([1,42*current(top,42)+3,42*current(traction,42)+3,current(top,52)+3/52]):
            M[i]+=v*dt
    for name,v in zip(('h','plus3_Wh','drive_plus3_Wh'),M):
        assert abs(float(row[name])-v)<.00001,(row,v)
    actual[p,k,n,j]=M
print('L23 future duty rows matched:', len(actual))
print('Worst leg per duty. U/D Wh at 42 V, U Ah at 42 and 52 V. Compare 624 Wh nominal or 12 Ah if derating applied to charge.')
for p in ('warm','stress'):
    for k,n in [('mixed3',1),('mixed4',1),('survey',1),('late',3),('late',6)]:
        rows = [actual[p,k,n,j+1] for j in range(n)]
        h,U,D,Ah52 = map(max,zip(*rows))
        print(f'{p:6} {k:6} {n} {U:8.2f} {D:7.2f} {U/42:6.2f} {Ah52:6.2f}')
        if n==1: continue
        t=sum(q[0]*60 for q in rows)+20*(n-1)
        w=[max(q[1:3]) for q in rows]
        for rate in (220.5,210,157.5):
            dt=[x*60/rate+30 for x in w[:-1]]
            wait=sum(max(0,a-60*b[0]) for a,b in zip(dt,rows[1:-1]))
            if rate==220.5:
                ref=next(q for q in table('updated_exchange') if q['yaw']=='future' and q['profile']==p and int(q['legs'])==n)
                for name,v in zip(('charged_min','recycle_min','stop_charge_min'),(t,t+wait,t+sum(dt))):
                    assert abs(float(ref[name])-v)<.00001
            print(f'  implied bulk {rate/42:.2f} A at 42 V model, exchange {t+wait:.2f} min, stationary {t+sum(dt):.2f} min')
        need=max(a/(b[0]-.5)/42 for a,b in zip(w,rows[1:-1]))
        print(f'  no wait bulk {need:.2f} A (no charge credit in final 30 min)')
print('Reference pricing only, packs / dollars with two chargers:', [(n, round(439.99*n+109.98,2)) for n in (2,4,6,12)])

# Compare the common voltage root to coupled.csv and replay the L23 180 W joint case.
def peak(E,R,arm,yaw,growth=0,bus=0):
    def amps(v):
        pa=(arm+yaw+2)/.82/(v-.14)
        return pa+129.94871795/.81/(v-.14)+54/.8/(v-.13)+10/v+.015+growth/E+bus/v,pa
    low,high=22,E
    for _ in range(55):
        v=(low+high)/2
        if v+R*amps(v)[0] > E-.2: high=v
        else: low=v
    return v-.14,*amps(v)
yawW={a['profile']:float(a['drive_W']) for a in table('l23-mission',inputs) if a['case']=='future'}
for q in table('coupled'):
    p=q['case']
    vals=peak(float(q['ocv']),float(q['ohm']),118 if p=='warm' else 240,yawW[p])
    for k,v in zip(('worst_terminal','supply_A','branchAM'),vals):
        assert abs(v-float(q[k]))<1e-6
print('Coupled peaks matched:',len(table('coupled')))
for p,arm,g in [('warm',118,0),('warm',118,3),('warm',180,0),('stress',180,0),('stress',240,0)]:
    V,A,pa=peak(42,.15,arm,yawW[p],g)
    print(f'{p:6} arm {arm} W +{g} W source, weakest terminal {V:.6f} V, total {A:.3f} A, PA {pa:.3f} A')
# Traction upper bound at 42 V under postulated R,d. Lower ohms would still require independent current proof.
print('Traction 42 V requested / max transfer / 20 A / 40 A W:',round(2800/.85+50,2),round(41.8**2/.6,2),20*(41.8-3),40*(41.8-6))


print('118 W warm +3 W common bus, weakest terminal V:',round(peak(42,.15,118,yawW['warm'],bus=3)[0],6))
for p,n in [('warm',3),('stress',6)]:
    legs=[actual[p,'late',n,j+1] for j in range(n)]
    # Recompute upper Ah at 52 V. It dominates even the 42 V drive Ah on these legs.
    assert all(q[3]>q[2]/42 for q in legs)
    wait=sum(max(0,60*a[3]/3.75+30-60*b[0]) for a,b in zip(legs,legs[1:-1]))
    print(p,n,'alternating pair exchange, 52 V constant, 3.75 A, min:',round(wait+sum(q[0]*60 for q in legs)+20*(n-1),2))
