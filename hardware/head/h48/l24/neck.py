"""L23 split shield. Origin and keyspace correspond to frozen L22. Units mm."""
from core import *
def rz(q,a):return q.rotate((0,0,0),(0,0,1),a)
def turn(profile,a,b):
    return rz(cq.Workplane('XZ').polyline(profile).close().revolve(b-a,(0,0),(0,1)).val(),a)
# 1:1 print tapers. Differential joggles turn paired outer covers into first-off pieces.
curve=[(149.5,894),(149.5,922),(148.5,923),(148.5,925),(121.5,952),(121.5,955),(137.2,970.7),(137.2,978.4)]
def shell(A,B,a,b):
    return turn([(r-A,z)for r,z in curve]+[(r-B,z)for r,z in curve[::-1]],a,b)
r=math.hypot(76,111);seat=145.1
def at(i):return math.degrees(math.atan2([111,111,-111,-111][i],[76,-76,-76,76][i]))
def plate(i):
    a=i*90
    # Leave .40 radial at all four hidden laps and .25 degrees at the mouths
    if i%2:A,B,C,D=2.25,87.75,-2,92
    else:A,B,C,D=-2,92,2.25,87.75
    q=shell(0,1.8,a+A,a+B).fuse(shell(2.2,4,a+C,a+D),shell(1.8,2.2,a+2.25,a+87.75)).clean()
    q=rz(q,-at(i))
    q=q.fuse(box(r+6,146.5,-6,6,894,921))
    for z in [901,916]:
        q=q.cut(cx(138,153,0,z,2.4),cx(seat,153,0,z,4.3))
    return rz(q.clean(),at(i))
def post(i):
    q=box(r-6,r+6,-5.9,5.9,881,922).fuse(cz(r,0,877.7,881.1,6.35))
    q=bore(q,r,0,876,894,2.5)
    for z in [901,916]:q=q.cut(cx(r-7,r+7,0,z,2))
    return rz(q,at(i))
def screw(i,z):
    q=cap(0,0,0,2,4,14,3,3.55).rotate((0,0,0),(0,1,0),90).translate((seat,0,z))
    return rz(q,at(i))
def retired(k):return k.startswith(('N9_','G2_'))or(k.startswith(('stay_1_','stay_-1_')))
def rear(k):return k in ('cable_rest','cable_keeper','T_plate') or k.startswith(('saddle_M3_','bench_cable','plug'))
def read(k):return dict(zip(Path(k+'.txt').read_text().splitlines(),cq.Shape.importBrep(k+'.brep').Solids(),strict=True))
if __name__=='__main__':
    m={x['id']:x for x in csv.DictReader(open('L22-mass.csv'))}
    N={}; additions={}
    for i in range(4):
        for name,q,d,mat in [('shell',plate(i),.00127,'PETG solid'),('boss',post(i),.0027,'Al'),('low',screw(i,901),.00785,'steel'),('high',screw(i,916),.00785,'steel')]:
            assert len(q.Solids())==1 and q.isValid(),(i,name)
            k='J23_'+name+str(i);N[k]=q.Solids()[0]
            additions[k]=dict(id=k,scope='common',material=mat,grams=round(vol(q)*d,6),bounds=brief(q),release=0)
    def idx(m):return round(sum(float(x['grams'])for x in m.values()),6)
    print('out',idx({k:x for k,x in m.items()if retired(k)}),'in',idx(additions))
    m={k:x for k,x in m.items()if not retired(k)}|additions
    save_cad('kit',N);export('kit',N)
    for tag in ['bench','joint']:
        before=unpack('L22-'+tag)
        A={k:rz(v,180) if tag=='bench' and rear(k)else v for k,v in before.items() if not retired(k)}|N
        print(tag,len(before),len(A))
        if tag=='bench':
            exit={k:rz(q,180)for k,q in read('exit').items()};save_cad('rear',exit)
            for k,v in A.items():
                if rear(k):m[k]['bounds']=brief(v)
        else:
            C=[dict(id=k,g=x['grams'],x=A[k].Center().x,y=A[k].Center().y,z=A[k].Center().z,release=0) for k,x in m.items()if x['scope']not in ('bench','workholding')]
            save('centres',C)
            print('nominal vehicle',len(C),sum(float(x['g']) for x in C),sum(float(x['g'])*x['z']for x in C)/sum(float(x['g'])for x in C))
        export(tag,A)
    save('mass',list(m.values()))
