"""R61 EE59. Independent power and calendar replay. Standard library, offline only."""
import csv,sys,hashlib,math,itertools
from pathlib import Path
from functools import lru_cache
p=Path(sys.argv[1])
def read(n):return list(csv.DictReader((p/(n+'.csv')).open()))
def find(n,**k):
    r,=[a for a in read(n) if all(a[i]==str(v) for i,v in k.items())]
    return r
def match(x,y):assert abs(float(x)-float(y))<.0001,(x,y)
# Compact service vectors, in minutes, upper Wh and drive Wh before EE59 mass and losses.
def vector(f):
    assert hashlib.sha256(f.read_bytes()).hexdigest()=='ac4f1c8374235270170f31a373b8ecb8f8c184285a6fc0b4292f2e3dde75430b'
    data=list(csv.DictReader(f.open()))
    def vals(k):
        return [(float(r['s'])/60,float(r['s'])*float(r['U'])/3600,float(r['s'])*float(r['D'])/3600)
            for r in data if r['route']==k and r['variant']=='frozen']
    def totals(z):return tuple(round(sum(c),9)for c in zip(*z))
    a=vals('survey')
    def group(ix,den=1):return totals([[q/den for q in a[i]]for i in ix])
    desk=totals((a[j]for j in (0,27,28,29)))
    # Through desk export U stays awake, no second yaw pickup, drive is isolated
    out=dict(M3=totals(vals('mixed3')),M4=totals(vals('mixed4')),all=totals(a),
        start=group((0,1,2,29)),room=group(list(range(3,13))+[19,20,22,23,24,25],24),
        lift=group(range(13,19),3),side=group([3],24),hold=a[21],retreat=a[26],
        remap=totals([group([12],12),group([20],27.75)]),
        desk=(desk[0],desk[1]-(101.86335481649-18.72609991453)*.14/.84/3600,0))
    return {n:tuple(round(c,8)for c in v)for n,v in out.items()}
v={'M3': (180.0, 627.46485949, 714.6569183), 'M4': (240.0, 834.30681185, 954.67904888), 'all': (469.37855867, 1935.75377086, 1866.26200748), 'start': (10.0, 33.64017996, 17.51348124), 'room': (13.63670278, 63.37059207, 66.34746326), 'lift': (13.66666667, 43.01722139, 32.82578731), 'side': (1.0, 2.998925, 5.07358958), 'hold': (30.0, 77.92681536, 57.17713525), 'retreat': (8.0, 23.9914, 40.58871666), 'remap': (4.0, 17.80378957, 18.45898818), 'desk': (58.097692, 168.89120762, 0)}
if len(sys.argv)>2:assert v==vector(Path(sys.argv[2]))

base0=111.76603475 # EE58 G56 light_link restored
mass=112.20378217+2*(9.6-6)+1.5+sum(float(r['volume'])*2.7e-6 for r in read('rackmass')if float(r['al_kg']))
match(mass,find('weight',head='A36_proxy',case='V2')['vehicle_kg'])
print('A36 EE59 pair mass kg',round(mass,5))
def bank(w):
    m,u,d=w
    return m,u/.94+m/60,d*mass/base0/.94+m/60
def minimum(V):return V*29*.8*.85*.8
budget=minimum(51.8)
for name,raw in [('mixed3',v['M3']),('mixed4',v['M4']),('survey',v['all'])]:
    t,u,d=bank(raw)
    q=find('endurance',option='V2',head='A36_proxy',climate='aged0',mean_V=51.8,conditioning=.94,route=name,variant='frozen')
    for a,b in ((u,'UWh'),(d,'DWh'),(t,'minutes'),(budget,'allow_Wh')):match(a,q[b])
    print(name,'Wh total, spare per unit, minimum mean V equal, max heavy share at nominal',*(round(x,5)for x in(u+d,budget-.5*(u+d),(u+d)/2/minimum(1),budget/(u+d))))
    hv=44.8*29.4*.8*.8-raw[1]/.94-raw[0]/60*62
    print('Hermes 80% scenario spare Wh, implied available mean base W',round(hv,2),round(62+hv*60/t,2))
pU,pD=673.1593117511/.94+1,703.16537493*mass/base0/.94+1
w=pU+pD
for fault,share in [('intact',.5),('one_open',1),('60pct_heavy',.6)]:
    match(w*share/42,find('peaks',option='V2',head='A36_proxy',conditioning=.94,fault=fault,Vloaded=42)['unit_A'])
print('overlap W upper drive sum, A per module or survivor at 42 V, single-pack minimum V at 31A',*(round(q,4)for q in(pU,pD,w,w/84,w/42,w/31)))
def floor(x):return (x-1)//8
@lru_cache(None)
def cell(a,b,distance):
    # One complete contiguous set of rooms from a+1 through b, no delay
    moves=(floor(a+1)>0)+(floor(b)-floor(a+1))+(floor(b)>0)
    groups={'start':1,'lift':moves,'side':distance*((a>0)+(b<24)),'room':b-a,'remap':int(a>0),'desk':int(b==24),'retreat':int(b==24)}
    t,u,d=bank(tuple(sum(v[k][i]*n for k,n in groups.items())for i in range(3)))
    return t,u+d,moves
delay=sum(bank(v['hold'])[1:])
def key(seq):return '-'.join(map(str,seq))
def leg(seq,distance=2):
    ends=[0,*itertools.accumulate(seq)]
    assert ends[-1]==24
    L=[cell(a,b,distance)for a,b in zip(ends,ends[1:])]
    active=30+sum(x[0]for x in L)
    worst=delay+max(x[1]for x in L)
    total=delay+sum(x[1]for x in L[:-1])
    return active,worst,total,sum(x[2]for x in L)
def duration(row,n,share):
    t,_,wh,_=row
    return t+6*(n-1)+wh*60/(.85*min(1000,42*10.3/share)-45)

pol=[q for q in read('policy') if q['head']=='A36_proxy' and q['conditioning']=='0.94' and q['variant']=='frozen' and q['one_way']=='2']
for seq in [(8,8,8),(7,7,6,4),(6,6,6,6),(5,5,5,5,4)]:
    r=leg(seq)
    for V in (42,48,51.8):
        for share in (.5,.55,.6):
            rows=[i for i in pol if i['layout']==key(seq) and float(i['Vmean'])==V and float(i['heavy_share'])==share]
            assert len(rows)==len(seq)
            match(minimum(V)-r[1]*share,min(float(k['unit_margin']) for k in rows))
            match(duration(r,len(seq),share),max(float(k['occupied_min']) for k in rows))
    print(key(seq),'active min, worst delayed Wh, worst recharge min, trips',round(r[0],4),round(r[1],4),round(duration(r,len(seq),.5),4),r[-1])
for n in (3,4,5):
    opts=[]
    for cuts in itertools.combinations(range(1,24),n-1):
        seq=tuple(b-a for a,b in zip((0,*cuts),(*cuts,24)))
        opts.append((seq,leg(seq)))
    bound=min(r[1] for seq,r in opts)
    print(n,'legs',len(opts),'best attainable worst-leg Wh',round(bound,3),'requires mean V at 55pct',round(.55*bound/minimum(1),3))
    for V,share in [(51.8,.50),(51.8,.55),(48,.55),(42,.50),(42,.55)]:
        ok=sorted((duration(r,n,share),-(minimum(V)-r[1]*share),seq,r[3])for seq,r in opts if r[1]*share<=minimum(V))
        if ok:
            dur,neg,s,k=ok[0]
            print(V,share,'count',len(ok),'quickest',key(s),'minutes',round(dur,2),'spare Wh',round(-neg,3),'rides',k)
        else: print(V,share,'none')

