"""Reconcile S33 moment ledger, EE33 service, loads and energy. All rows held."""
from core35 import *
from math import sqrt, sin, cos, radians, hypot, pi
import sys


def read(f):
    return list(csv.DictReader(f.read_text().splitlines()))


def pack(m,c):
    return np.array([m,*(m*np.array(c))])


def power(drive,upper=116):
    # EE33 adverse conversion and two wiring losses. Raw pack at 25.6 V.
    def low(v,r,w):
        return 2*w/(v+sqrt(v*v-4*r*w))
    b=low(23.37,.1,drive)
    i=low(25.6,.205,upper+23.37*b/.84)
    return 25.6*i


def energy(p,n,lifts,visits):
    sec=210*n+120*lifts+180*visits+480
    t=60*n+lifts*360+600
    u=60*(n+visits)+40*lifts
    reset=60*(n+visits+lifts)
    return (sec*power(p)+t*power(0)+u*power(0,233.888589)+reset*220)/3600


def record(out,name,rows):
    save(out/(name+".csv"),[{k:round(float(v),6) if isinstance(v,(float,np.floating))else v for k,v in r.items()}|{"release":0}for r in rows])


def run(src,results,out):
    out.mkdir(exist_ok=False,parents=True)
    assert hashlib.sha256((src/"mass.csv").read_bytes()).hexdigest()=="aefe63210e6fb05d101a08de02b93c3d356c1d00b445c77575335e929ca17cdd"
    mass=read(src/"mass.csv")
    ref={r["id"]:r for r in read(src/"parts.csv")}
    assert hashlib.sha256((src/"parts.csv").read_bytes()).hexdigest()=="3c28ba314d1afddc3d2e7e8c4e0564d4002618f3ec522b16bf25b08a4589e7e2"
    def vector(s):return np.fromstring(s,sep=" ")
    # Nominal material proxies. Each current S33 item is removed once.
    with zipfile.ZipFile(results/"inspection.zip")as z:
        new=cq.Shape.importBrep(io.BytesIO(z.read("bay.brep"))).Solids()
    new=dict(zip([r["id"]for r in read(results/"inspection.csv")if r["view"]=="bay"],new,strict=True))
    from core35 import load as load_parked
    raw=load_parked()
    front=np.zeros(4)
    fixed=np.zeros(4)
    def old(k):return pack(float(ref[k]["kg"]),vector(ref[k]["centroid_mm"]))
    for row in read(results/"changes.csv"):
        k,prior=row["part"],row["s33"]
        rho=float(row["density_g_cm3"])/1e6
        d=pack(float(row["mass_g"])/1000,new[k].Center().toTuple())
        if prior in ref:d-=old(prior)
        else:d-=pack(raw[prior].Volume(1.e-7)*rho,raw[prior].Center().toTuple())
        fixed+=d
        if k.startswith(("T8_","T9_","J24_")):front+=d
    swap=front-old("A60_case")
    module=np.zeros(4)
    for r in read(results/"carrier.csv"):
        if r["scope"]=="shop"or not r["kg"]:continue
        t=pack(float(r["kg"]),vector(r["center"]))
        if r["scope"]=="swap":module+=t
        if r["id"] in ref:swap-=old(r["id"])
        swap+=t
    assert abs(fixed[0]-.053065)<.0001
    assert abs(energy(85,24,3,6)-817.790807)<.001
    print("changes kg",fixed[0],swap[0],"module",module[0],module[1:]/module[0])
    ledger=[]
    reactions=[]
    test_trips=[("one",24,3,6),("mid_first",12,1,3),("mid_last",12,2,3),
                ("half",12,3,3),("ground",8,0,2),("upper",8,2,2)]
    for i,r in enumerate(mass):
        if r["case_out"]!="0":continue
        for k,change,wh in [("fixed",fixed,1440),("cassette",swap,720)]:
            for allowance in (0.,.5):
                t=pack(float(r["kg"]),vector(r["cg"]))+change+pack(allowance,[130,0,370])
                m=t[0]
                x,y,z=t[1:]/m
                P=85*m/64.33761744
                temp=dict(case=i,kind=k,tier=r["tier"],base=r["base"],credit=r["credit"],
                          margin_hardware_kg=allowance,delta_kg=change[0],kg=m,x=x,y=y,z=z,
                          scaled_W=P,above_85_W=P-85,comparison_W=power(P),dispatch_Wh=.60*wh)
                for name,n,l,v in test_trips:
                    w=energy(P,n,l,v)
                    temp[name+"_Wh"]=w
                    temp[name+"_margin_Wh"]=.6*wh-w
                ledger.append(temp)
                if allowance<.5:continue
                for sign in (-1,1):
                    for load in (5.,22.2,35.):
                        h,contact=(1.3716,-.2775) if load==5 else (1.016,-.263)
                        for a in (-45,0,45):
                            F=load*sign
                            fx,fy=F*cos(radians(a)),F*sin(radians(a))
                            moment=.458*fy-contact*fx
                            L,R=(-fx+moment/.236)/2,(-fx-moment/.236)/2
                            assert abs(.236*(R-L)+moment)<1.e-6
                            W=9.80665*m
                            u,v=(x+8)/1000+h*fx/W,y/1000+h*fy/W
                            for stem in (.158,.098):
                                slope=(.236-.171)/stem
                                edge=min(stem-abs(u),(.236-abs(v)-slope*abs(u))/hypot(1,slope))
                                for share in (.5,.7,.9):
                                    w=W*(1-share-abs(u)/stem)/2
                                    p=.5*(1+v/(share*.236+(1-share)*.171))
                                    N=[W*share*j for j in (p,1-p)]
                                    mu=max(abs(L)/N[0],abs(R)/N[1],load/(W*share))
                                    reactions.append(dict(case=i,kind=k,kg=m,contact_N=F,angle=a,
                                        halfspan=stem,drive_share=share,margin_Nm=edge*W,
                                        light_caster_row_N=w,grip_necessary=mu if w>=0 else "",
                                        hold_Nm=.0705*max(abs(L),abs(R)),
                                        single_L_loss_Nm=abs(moment-.236*fx),
                                        single_R_loss_Nm=abs(moment+.236*fx),
                                        sharp6_35_Nm=1.5*share*W/2*sqrt(2*.0705*.00635-.00635**2)))
    record(out,"mission",ledger)
    record(out,"contact",reactions)
    for name in ("cassette","fixed"):
        seg=[q for q in ledger if q["kind"]==name]
        print(name,len(seg))
        for key in ("kg","z","scaled_W","one_margin_Wh","mid_last_margin_Wh","upper_margin_Wh"):
            d=[q[key]for q in seg]
            print(key,round(min(d),3),round(max(d),3))
        p=[r for r in reactions if r["kind"]==name and r["drive_share"]==.7]
        print("edge at 70%",min(r["sharp6_35_Nm"] for r in p),max(r["sharp6_35_Nm"] for r in p))
        print("support",sum(r["light_caster_row_N"]<0 for r in p),"of",len(p))
    # X extent of floor contacts on the two liner rails and the independent
    # bed. No credit for pull force or any tether supporting vertical load.
    support=[]
    for extra in (0,.5):
        total=module+pack(extra,[130,0,370])
        cx=total[1]/total[0]
        for lost in ("none","rear","forward","bed","short"):
            start=143 if lost=="short"else 45
            for mm in range(406):
                spans=[]
                for name,q,r in (("rear",-38,-18),("forward",18,38),("bed",start,548)):
                    if name==lost:continue
                    l=max(mm-115,q)
                    u=min(mm+135,r)
                    if u>l:spans.extend([l,u])
                margin=min(cx+mm-min(spans),max(spans)-cx-mm)if spans else None
                support.append(dict(dx=mm,lost=lost,added_kg=extra,cx=cx+mm,
                                    signed_margin=margin if margin is not None else "",
                                    overturn_pull_N=max(0,margin)*9.80665*total[0]/56 if margin is not None else 0,
                                    unsupported=int(margin is None or margin<0)))
    record(out,"support",support)
    print("support min",min(r["signed_margin"]for r in support if r["lost"]=="none"))
    for loss in ("none","rear","forward","bed","short"):
        print(loss,sum(r["unsupported"]for r in support if r["lost"]==loss))
    # Independent load screens. These are demands, not ratings.
    cases=[]
    for increment in (0,.5):
        mass=module[0]+increment
        for accel in (1,2,3):
            force=mass*9.80665*accel
            for shared in (1,2):
                f=force/shared
                cases.append(dict(kg=mass,g=accel,n_paths=shared,N=force,per_N=f,
                    guide_pad_MPa=f/(20*188),gate_moment_Nm=f*.048,gate_root_4x24_MPa=f*48/(24*4**2/6),
                    M5_single_shear_MPa=f/14.2,rail_end_moment_Nm=f*.079,
                    M5_uplift_couple_N=f*64/124,
                    pin_double_MPa=force/(2*pi*4**2),pin_ear_bearing_MPa=force/(8*10),
                    drawbar_6x35_MPa=force*176/4/(35*6**2/6),floor_2x188_MPa=force*56/4/(188*2**2/6)))
    record(out,"demand",cases)


if __name__=="__main__":
    run(*(Path(x)for x in sys.argv[1:]))
