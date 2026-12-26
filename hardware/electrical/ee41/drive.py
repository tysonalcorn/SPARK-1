"""Independent four-contact calculation, no control code. Distances in metres."""
from pathlib import Path
import hashlib,math,csv,sys,itertools
D,out=map(Path,sys.argv[1:]);out.mkdir(exist_ok=True)
def read(k,h):
    f=D/(k+'.csv')
    assert hashlib.sha256(f.read_bytes()).hexdigest()==h
    return list(csv.DictReader(f.open()))
def save(k,rows):
    with (out/(k+'.csv')).open('w',newline='')as f:
        w=csv.DictWriter(f,list(rows[0])+['release'],lineterminator='\n');w.writeheader()
        for row in rows:w.writerow({x:round(v,7)if type(v) is float else v for x,v in row.items()}|{'release':0})
climb=read('four-climb','3db3d7065a97847c1753377693c2cc08e4f9e6e6b55f7f6dbcf027ca61aedbad')
check=read('stop-summary','82364c7935747c120f25d99b71420be93c5286cb61a6fe53d10984a8e1c917b0')
g=9.80665; b=.238; signs=(-1,1); contacts=list(itertools.product(signs,repeat=2))
def forces(m,xf,X,y,k):
    front=(X+.2)/(xf+.2)
    return [m*g*((front if i==1 else 1-front)/2+(y/b+i*k)*j/4)for i,j in contacts]
def load(h,R,x,y,z,k,mode,m):
    lever=math.sqrt(h*(2*R-h));r=R-h
    normal=forces(m,.2+lever,x-h*z/.4-.055*z,y,k)
    demand=[];mu=[]
    for wheel in ([None]if mode=='distributed'else [2,3]):
        drag=[.055*(n if wheel==None else (m*g if w==wheel else 0))for w,n in enumerate(normal)]
        assert abs(sum(drag)-.055*m*g)<1e-8
        t=[1.5*(n*lever+d*r if j>=2 else d*R)for j,(n,d)in enumerate(zip(normal,drag))]
        demand.append((wheel,t))
        mu.extend([(v/1.5)/(n*r-d*lever) if j>=2 and n*r>d*lever else (999 if j>=2 else d/n)
                    for j,(n,d,v)in enumerate(zip(normal,drag,t))])
    return demand,max(mu),min(normal)/(m*g)
data=[];peak=[];kt=16.586*.00706155183
for row,line in enumerate(climb,2):
    R,h,x,y,z,k=[float(line[f])for f in 'Rhxyzk'];mode=line['mode']
    d,mu,min_n=load(h,R,x,y,z,k,mode,110)
    assert abs(max(max(t)for w,t in d)-float(line['factored_Nm']))<1e-6
    assert abs(mu-float(line['worst_mu']))<1e-6 and abs(min_n-float(line['min_fraction']))<1e-6
    assert int(line['contact_ok'])==int(min_n>=.03 and mu<=.8)
    if R!=.10:continue
    for mass,eff in itertools.product((110.,118.5),(.7,.9)):
        choices,mu,n=load(h,R,x,y,z,k,mode,mass)
        for wheel,t in choices:
            amps=[v/(28*kt*eff) for v in t]
            wheel_w=sum(v*.06/(R-h if j>=2 else R) for j,v in enumerate(t))
            cu=1.5*.254*1.3*sum(v*v for v in amps)
            traction=(wheel_w/eff+cu)/.90+20
            # Nominal auxiliaries and legacy brake placeholders. One 1 V blocking drop charged on drive branch.
            service=(71.131765+34+55)/.90+12+10
            bus=service+traction+(traction+12)/40
            low_v_oc=41+bus*.35/41
            data.append(dict(line=row,h=h,kg=mass,mode=mode,drag_index=wheel if wheel!=None else 'all',
                eta=eff,worst_mu=mu,min_fraction=n,contact_envelope=int(n>=.03 and mu<=.8),max_Nm=max(t),
                max_motor_A=max(amps),wheel_W=wheel_w,Cu_W=cu,traction_W=traction,bus_at_floor_W=bus,
                floor_A=bus/41,Voc_at_035=low_v_oc,max_R_42V=41/bus,above_33=int(max(t)>33),
                over_10p3_proxy=int(max(amps)>10.3),motor_rpm=28*.06*30/math.pi/(R-h)))
for h,mode,m,ef in itertools.product((.00635,.0127),('distributed','one edge takes drag'),(110.,118.5),(.7,.9)):
    a=[r for r in data if(r['h'],r['mode'],r['kg'],r['eta'])==(h,mode,m,ef)]
    peak.append(dict(h=h,mode=mode,kg=m,eta=ef,scenarios=len(set(r['line']for r in a)),
        eligible=len(set(r['line']for r in a if r['contact_envelope'])),**{key:max(r[key]for r in a)for key in
        'worst_mu max_Nm max_motor_A Cu_W traction_W floor_A Voc_at_035'.split()},limiting_R=min(r['max_R_42V']for r in a)))
save('demand',data);save('upper',peak)
# Solve left/right brake force intervals independently. 90 mm replay then 100 mm study.
summary=[]
for R,line in itertools.product((.09,.1),check):
    h=float(line['lip_mm'])/1000; y=float(line['y']); mu=float(line['mu']); F=float(line['contact']); fault=line['fault']
    lever=math.sqrt(h*(2*R-h)); r=R-h
    counts=[0,0,0,0];gap=0
    for x,z,k,m,hand,side in itertools.product((-.038,.038),(.5,.6),(-.05,.05),(76.9,99.16,110),signs if F else [1],signs if fault.startswith('one ') else [0]):
        a=.3+.02*g; demand=m*a+F; yaw=y*demand+hand*.31*F
        n=forces(m,.2-lever,x+a*z/g+F*.93/(m*g)+h*z/.4,y,k)
        lo=[0,0];hi=[0,0];tm=[(demand+s*yaw/b)/2 for s in signs]
        for (i,j),v in zip(contacts,n):
            low=-v*lever/r if i>0 else 0
            high=v*(mu*r-lever)/(r+mu*lever) if i>0 else v*mu
            if fault=='all locked': low=high
            if j==side and (fault=='one side' or fault==('one front' if i>0 else 'one rear')): high=low
            lo[(j+1)//2]+=low;hi[(j+1)//2]+=high
        support=min(n)>=.03*m*g
        error=max(max(x-y,y-z) for x,y,z in zip(lo,tm,hi));gap=max(gap,error)
        for ii,flag in enumerate((1,support,max(lo[1],demand-hi[0])<=min(hi[1],demand-lo[0]),support and error<=0)):counts[ii]+=int(flag)
    keys='total support longitudinal balanced'.split()
    if R==.09:
        assert counts==[int(line[q])for q in keys],(line,counts)
        assert abs(gap-float(line['worst_short_N']))<1e-6
    summary.append(dict(R=R,h=h,y=y,mu=mu,contact=F,fault=fault,**dict(zip(keys,counts)),gap_N=gap))
save('stop',summary)
print(len(climb),len(data),len(summary))
