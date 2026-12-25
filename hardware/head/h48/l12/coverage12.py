"""Optical checks with inferred native optics from L11. No sensing."""
from sensors import *
from sight import basis
from itertools import product
def floors(body):
    data=[]
    for k,(p,a,e)in stations().items():
        if not e:continue
        u,t,n=basis(a,e)
        for cone in [0,9,12]:
            targets=[]
            blocks=[]
            for j in [0]if not cone else range(0,360,5):
                x,y=optic.vec(j)
                v=u+tan(radians(cone))*(x*t+y*n)
                for dy in [-1.5,1.5]:
                    o=np.array(p)+dy*t
                    q=o-v*o[2]/v[2]
                    targets.append(q)
                    hit=body(o,v,high=np.linalg.norm(q-o))[1]
                    if hit!='.':blocks.append(hit)
            A=np.abs(np.array(targets))
            lead=np.min(A[:,0])-(240 if k[0]=='F'else 256)
            # A sensitivity, assuming a perpendicular, full-width straight drop only.
            reserve=lead-3-3*tan(radians(40+cone))
            data.append(dict(site=k,half=cone,rays=len(targets),hits=len(blocks),blockers=' '.join(sorted(set(blocks))),
                       x_min=round(min(A[:,0]),3),x_max=round(max(A[:,0]),3),y_min=round(min(A[:,1]),3),y_max=round(max(A[:,1]),3),
                       lead_min=round(lead,3),net_after_pose=round(reserve,3)))
    emit(Q/'floor.csv',data)
    print("floor",sum(r['rays']for r in data),sum(r['hits']for r in data))
    def T(x):return tan(radians(x))
    rows_out=[]
    for pitch,centers in [(25,[174,228]),(31,[170,207,244]),(31,[96,133,170,207,244]),(40,[96,133,170,207,244])]:
        at=267+154*T(pitch)
        for half in [9,8,7]:
            for stress in (0,1):
                widths=[]
                for dx,dy,dz,dp,da in product((-stress,stress),repeat=5):
                    theta=radians(pitch+dp)
                    yaw=radians(da)
                    a,b,c=sin(theta)*cos(yaw),sin(theta)*sin(yaw),cos(theta)
                    x=at-267-dx*3
                    z=154+dz*3
                    cos2=cos(radians(half))**2
                    k=a*x+c*z
                    A=cos2-b*b
                    D=(b*k)**2-A*(cos2*(x*x+z*z)-k*k)
                    assert D>=0
                    for aperture in [-1.5,1.5]:
                        lo,hi=[(b*k+t*sqrt(D))/A+dy*3+aperture for t in (-1,1)]
                        widths.append((lo,hi))
                left=max(x[0]for x in widths)
                right=min(x[1]for x in widths)
                rows_out.append(dict(pitch=pitch,count=len(centers),half=half,challenge=stress,aft_line_x_abs=round(at,5),
                    lo=round(centers[0]+left,5),hi=round(centers[-1]+right,5),
                    overlap=round(right-left-max(np.diff(centers)),5),inside_margin=round(81-centers[0]-left,5),
                    outside_margin=round(centers[-1]+right-261,5)))
    emit(OUT/'patch.csv',rows_out)
    stops=[]
    for pitch,ms,v,dec in product((25,31,40),(80,160,240,300,540),(.06,.1,.15,.25),(.35,.60)):
        halt=ms*v+500*v*v/dec+10
        x=264+151*T(pitch-1-12)
        bound=264+151*(T(pitch-1-12)*cos(radians(1))-T(pitch+1+12)*sin(radians(1)))
        stops.append(dict(pitch=pitch,delay_ms=ms,speed=v,braking=dec,required=round(halt,5),rear_R36=round(x-256-halt,5),
               front=round(bound+(20 if pitch>25 else 0)-240-halt,5),rear=round(bound-256-halt,5),rear_delay_ms=round((bound-256-10-500*v*v/dec)/v,3)))
    emit(OUT/'stop.csv',stops)

def fine(body):
    options={k:(np.array(p),*basis(a,e)[:2])for k,(p,a,e)in stations().items()if not e}
    results=[];boundary=[]
    def probe(o,radius,inset):
        target=radius*optic.vec(o)+[-8,0]
        scan=[]
        for unit,(x,y,z)in mount.CEN.items():
            start=np.array((x-np.sign(x)*inset,y,z+29.8))
            v=np.r_[target-start[:2],0]
            dist=np.linalg.norm(v)
            scan.append('range'if dist<50 else body(start,v,{'Laser'+unit},high=dist)[1])
        if '.'in scan:return scan,0,'C1'
        best=(1.e3,'missing')
        for k,(p,u,t)in options.items():
            v=np.r_[target-p[:2],0.]
            if v@u<40 or v@u>300:continue
            theta=1+degrees(atan2(abs(v@t)+2.5,v@u-1))
            if theta>20:continue
            if any(body(p+dy*t,v-dy*t,high=np.linalg.norm(v-dy*t))[1]!='.'for dy in (-1.5,1.5)):continue
            best=min(best,(theta,k))
        return scan,*best
    for inset in [0,3]:
        for radius in (300,290):
            for center in (0,90,270):
                worst=(0.,0.,'')
                gaps=[]
                counts=Counter()
                for j in range(-800,801):
                    angle=center+j/100
                    (front,rear),d,k=probe(angle,radius,inset)
                    counts[k]+=1
                    if d>9:gaps.append(j)
                    if d>worst[0]:worst=(d,angle,k)
                    if (center==0 and abs(j)in [0,225,625,629,630,635,641,642,650])or(center and j%50==0):
                        boundary.append(dict(R=radius,inset=inset,bearing=angle,F=front,A=rear,best=k,stress_deg=round(d,6)))
                results.append(dict(R=radius,inset=inset,center=center,n=1601,dual_miss=1601-counts['C1'],
                                    gaps=len(gaps),offset_hundredths=optic.spans(gaps),
                                    worst_deg=round(worst[0],6),at=worst[1],site=worst[2]))
        print('fine',inset,[v['gaps']for v in results[-6:]])
    emit(OUT/'seams.csv',results)
    emit(OUT/'witness.csv',boundary)
