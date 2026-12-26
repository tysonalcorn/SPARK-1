"""Independent S54 and G56 trajectory envelopes. No hardware, control or motion approval. Needs NumPy."""
import numpy as np,math,csv,sys
from pathlib import Path
U=np.arange(-8000.,8001.)*.05
def frame(key):
    g=(key!='S54')
    # x,y,z minimum,radius,face width, upward travel. mm.
    a=[(x,y,0.,70.,44.,0)for y in (236,-236)for x in (176,-202)]
    a += [(181 if g else 182,-5,4 if g else 1.5,50,40,0 if g else 4.6),
          (-206,-5,3.5,50,40,0 if g else 2.1)]
    a += [(58,y,5.75 if key=='G56raised' else 5,40,30,0)for y in (198,-198)]
    return np.array(a).T
def span(key,head,dh,yaw,model):
    x,y,clear,radius,width,limit=frame(key)
    t=math.radians(yaw)
    # Wheel centre track. Near and far force the edge contact to the corresponding side of the roller face.
    off=(head*(x*math.cos(t)-y*math.sin(t)))
    bias=np.zeros(8)
    if model=='early':bias[4:6]=20
    if model=='late':bias[4:6]=-20
    if model=='flat':bias=width/2
    a=U[:,None]+off[None,:]
    def sag(d):
        return np.sqrt(np.maximum(0,radius**2-np.maximum(0,d)**2))-radius
    # A finite-width cylindrical tire can bridge with opposite edges. Rigid faces only.
    b=bias*abs(math.sin(t))
    e=np.maximum(sag(a+31.75+(-b if model=='flat' else b)),dh+sag(-a-b))-clear
    lf,lr,rf,rr=e[:,:4].T
    def line(f,r,xx):return r+(f-r)*(xx+202)/378.
    slope=(lf-lr-rf+rr)/378.
    d=line(lf,lr,-45)-line(rf,rr,-45)
    wanted=e[:,4:]-line(rf[:,None],rr[:,None],x[4:])-d[:,None]*(y[4:]+236)/472
    residual=wanted-limit[4:]
    def station(A):
        k,l=np.unravel_index(A.argmax(),A.shape)
        return (float(A[k,l]),float(U[k]),('front','rear','left','right')[l])
    p,u,label=station(residual)
    return (*wanted.max(0),p,u,label,np.degrees(np.abs(slope).max()),int(np.count_nonzero(np.any(residual>1.e-7,axis=1))))
if __name__=='__main__':
    target=list(csv.DictReader((Path(sys.argv[1])/'paths.csv').open()))
    c=0
    for r in target:
        if float(r['gap'])!=31.75:continue
        a=span('S54',1,float(r['rise']),float(r['yaw']),'early' if int(r['lead']) else 'centre')
        assert max(abs(a[i]-float(r[k]))for i,k in enumerate(('nose','heel','left','right')))<1.e-6
        assert abs(a[-2]-float(r['abs_deg']))<1.e-6
        c+=1
    print(c,'S54 source rise/gap witnesses independently matched on four supports and hinge angle')
    print('version,heading,rise_mm,model,peak_excess_mm,at_yaw_deg,station_mm,element,max_rocker_deg,straight_excess_mm,exceedance_yaws_of_7')
    for key in ('S54','G56','G56raised'):
        for head in [1,-1]:
            for h in [6.35,-6.35,12.7,-12.7]:
                for model in ['centre','early','late','flat']:
                    tests={a:span(key,head,h,a,model) for a in [0,1,-1,2,-2,5,-5]}
                    y=max(tests,key=lambda k:tests[k][4]);tr=tests[y]
                    print('%s,%s,%g,%s,%.4f,%d,%.2f,%s,%.4f,%.4f,%d'%(key,'nose' if head==1 else 'tail',h,model,tr[4],y,tr[5],tr[6],max(a[-2]for a in tests.values()),tests[0][4],sum(a[-1]>0 for a in tests.values())))

