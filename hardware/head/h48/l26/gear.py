"""Two 20 degree unshifted module 1 tooth sets. Nominal geometry only.
No KHK CAD or tooth modifications. All coordinates mm."""
import numpy as np,math,csv
from pathlib import Path
pi=np.pi;a=math.radians(20)
def flank(z,R):
 r=z/2;b=r*math.cos(a);t=np.arccos(np.clip(b/R,0,1))
 return pi/(2*z)+math.tan(a)-a-(np.tan(t)-t)
def polar(z):
 r=z/2;ra=r+1;rf=r-1.25
 radii=np.linspace(max(rf,r*math.cos(a)),ra,81)
 w=flank(z,radii);v=np.r_[rf,radii,ra,radii[::-1],rf]
 phi=np.r_[-w[0],-w,w[-1],w[::-1],w[0]]
 return np.r_[v,rf]*np.exp(1j*np.r_[phi,2*pi/z-w[0]])
def section(z,count,phase=0):
 w=polar(z)
 return np.concatenate([w*np.exp(1j*(phase+2*pi*i/z))for i in count])
def margin(points,z,phase):
 R=np.abs(points);phi=np.abs((np.angle(points)-phase+pi/z)%(2*pi/z)-pi/z)
 return np.minimum(R-(z/2-1.25),np.maximum(R-(z/2+1), (phi-flank(z,R))*R))
def run():
 rows=[];Q=section(18,range(-4,5),pi);T=section(162,range(-5,6))
 for d in [-.20,-.15,-.125,-.1,-.05,0,.05,.10,.20]:
    c=90.125+d
    for k in range(61):
        theta=k*pi/30/18;w=-theta/9
        e=margin(Q*np.exp(1j*theta)+c,162,pi/162+w).min()
        f=margin(T*np.exp(1j*(pi/162+w))-c,18,pi+theta).min()
        rows.append([d,c,k,math.degrees(theta),math.degrees(w),min(e,f),int(min(e,f)<-1e-6),0])
    print(d,sum(i[-2]for i in rows[-61:]),min(i[-3]for i in rows[-61:]))
 with open('mesh-gap.csv','w')as f:
    wr=csv.writer(f,lineterminator='\n');wr.writerow('offset center k pinion_deg ring_deg signed_boundary_indicator_mm penetration release'.split());wr.writerows(rows)
def make():
 from core import cq,save_cad
 def body(z,count,p,x):
    q=section(z,count,p)
    # decimate each flank for STEP sector checks
    pts=[]
    for i in count:
        a=polar(z);sel=np.r_[0,1:82:8,82:163:8,163,164];sel=sel[sel<len(a)]
        q=a[sel]*np.exp(1j*(p+i*2*pi/z))
        for u in q:
            if not pts or abs(u-pts[-1])>1.e-6:pts.append(u)
    r=4.2 if z==18 else 73
    for angle in np.linspace(np.unwrap(np.angle(pts))[-1],np.unwrap(np.angle(pts))[0],25):pts.append(r*np.exp(1j*angle))
    return cq.Workplane('XY').polyline([(float(v.real+x),float(v.imag)) for v in pts]).close().extrude(10).val().translate((0,0,966.7))
 A=body(162,range(-4,4),pi/162,0)
 B=body(18,range(-2,2),pi,90.125)
 print('STEP',A.isValid(),B.isValid(),A.intersect(B).Volume())
 save_cad('mesh-sectors',{'ring_8':A,'pinion_4':B})
if __name__=='__main__':run();make()
