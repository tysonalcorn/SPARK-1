"""Manufacturer dimension checks and inverse Type 8981.29001 size 100 package trial. Not a vendor drawing."""
from neck import *
D=unpack('joint')
A=D|read('rotary');g={}
# Fixed mounting plane at Z949.5. Shaft step Z932.85. Keep a Ø34 through route.
z=949.50;p=z-16.65;l=z-22.4
g['coil_bound']=drill(ring(31.5,54,p,z),50,z-10,z+1,2.5,3,90)
g['disc_bound']=drill(ring(23.5,54,l,p),27,l-1,p+1,1.7,10,0)
g['carrier_trial']=drill(ring(32,58.5,z,z+5),50,z-1,z+6,2.9,3,90)
for i,(x,y)in enumerate(station(50,3,90)):
    g['coil_M5_'+str(i)]=cap(x,y,z+5,2.5,5,14,4,4.25)
g['piloted_hub']=drill(ring(17,29.3,p,959.2),27,p-1,p+12,1.5,10,0).fuse(ring(17,23.48,p-1.5,p)).fuse(ring(17,23.44,888,p-1.5)).clean()
for i,(x,y) in enumerate(station(27,10)):
    g['disc_M3_'+str(i)]=cap(x,-y,0,1.5,3,14,2.5,2.84).rotate((0,0,0),(1,0,0),180).translate((0,0,l))
for k,q in A.items():
    if k=='TBM2G09413A'or k.startswith(('motor','driver_M3')):g['lower_'+k]=q.translate((0,0,-14))
for x0,y0 in station(20.2,2,45):g['piloted_hub']=bore(g['piloted_hub'],x0,y0,887,900,1.5)
base=D['rotary_driver'].intersect(box(-25,25,-25,25,897,903))
g['short_bridge']=base.translate((0,0,-14)).fuse(cz(0,0,788,883,6.3))
for k,q in g.items():assert len(q.Solids())==1 and q.isValid(),k
save_cad('rejected-100',g)
rows=[]
def check(case,G,B):
 for k,v in G.items():
    for j,b in B.items():
        if k==j or not overlap(bb(v),bb(b)):continue
        h=vol(v.intersect(b))
        rows.append(dict(trial=case,item=k,other=j,mm3=h,release=0))
        if h>.0001:print(case,k,j,round(h,3))
obs={k:q for k,q in A.items() if k in ('housing','inner_clamp','outer_clamp','Y_plate','fork')or k.startswith(('case_M4','upper','outer_M3','inner_M4'))}
check('fit',g,obs)
check('internal',g,g)

save('brake-interference',rows)
m=[]
for label,torque,outer,d1,h,s,w,feed,hold in [(90,6,98,40,21.9,16.15,.67,71.6,8),(100,9,108,47,22.4,16.65,.81,83.4,9.3)]:
 for n in [0,120,500]:
    m.append(dict(size=label,kg=w,old_spool_radial=d1/2-23.44,old_bore_radial=47.08-outer/2,old_axial_no_seat=23.01-h,nominal_Nm=torque,at120=torque*.7,shock_shortfall=16.7693715-torque,release_count=n,coil_Wh=((5892-n*.14)*hold+n*.14*feed)/3600,required_zero_coil_time_per_start=(feed/hold-1)*.14,release=0))
save('brake',m)
