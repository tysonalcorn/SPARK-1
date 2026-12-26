"""Independent G42 demand checks and a conditional braking boundary. No hardware output."""
from verify import *
import math
g=9.80665
def same(a,b):assert abs(float(a)-b)<1.2e-6,(a,b)
passes=Counter();maxt=Counter();floor=Counter();nr=Counter()
for r in table('G42','traction'):
 d={k:float(v)for k,v in r.items()}
 m=d['upper_kg'];gross=m+70
 frac=(m*d['upper_y']+70*.02)/gross/.2645
 force=gross*(.30+d['drag']*g)
 high=force*(1+frac)/2
 tau=high*.075
 eta=d['efficiency'];Nm=.95*8*eta
 key=int(gross),d['drag']
 nr[key]+=1
 same(r['wheel_Nm'],tau);same(r['motor_rpm'],8*.06*30/(.075*math.pi))
 same(r['ratio'],Nm/tau)
 share=high/(.60*.85*gross*g/2)
 same(r['required_share'],share)
 ok=share<=d['drive_share']and tau<=Nm/1.5
 assert int(d['screen'])==ok
 passes[key]+=ok;maxt[key]=max(maxt[key],tau);floor[key]=max(floor[key],share)
print('All',sum(nr.values()),'modeled traction tuples agree. Rated torque proxy at 3000 rpm only. Actual comparison rpm',round(8*.06*30/(.075*math.pi),4))
for k in sorted(nr):
 if k[0] not in (110,125):continue
 print('Gross, drag',k,'pass',passes[k],nr[k],'worst required Nm',round(maxt[k],4),'min effective drive fraction',round(floor[k],4),'min efficiency for 1.5x',round(1.5*maxt[k]/7.6,4))
for r in table('G42','fault-budget'):
 v,t,a,d=[float(r[k])for k in ('v0','dly','drive_accel','decel')]
 peak=v+a*t
 same(r['required_m'],(peak+v)*t/2+peak**2/(2*d))
# Keep 40 mm erosion plus the 20 mm reserve in the study. Separate orthogonal tip screens.
motion=[['upper_kg','axis','gross','cg_xy_m','cg_z_m','residual_m','limit_m_s2','fault_delay_s_if_decel_at_limit','release']]
def stop_time_bound(d,v=.06,a=2.4,x=.20):
 # S = (v_peak^2-v^2)/(2a) + v_peak^2/(2d)
 return (math.sqrt((2*x*a+v*v)*d/(a+d))-v)/a
for mass in (0,10,40,55):
 xyz={0:(0,0,0),10:(.025,.025,.52),40:(.10,.08,.85),55:(.10,.08,.85)}[mass]
 M=mass+70;Z=(70*.411+mass*xyz[2])/M
 for axis,x0,u in [('fore',.198,xyz[0]),('side',.158,xyz[1])]:
  offset=(70*.02+mass*u)/M
  residual=x0-.04-.02-offset
  lim=residual*g/Z
  motion.append([mass,axis,M,offset,Z,residual,lim,stop_time_bound(lim),0])
  if mass==40 and axis=='side':
   match=next(r for r in table('G42','restriction')if r['base']=='base worst' and r['upper']=='full challenge' and r['erosion']=='0.04')
   same(match['max_axis_accel'],lim)
  if mass>=40:print('Upper',mass,'kg',axis,'screen limit',round(lim,4),'m/s2, latest hypothetical brake time',round(1000*stop_time_bound(lim),2),'ms')
write('braking.csv',motion)
v=.06;ad=2.4;t=.3;peak=v+t*ad;travel=(v+peak)*t/2
print('0.3 s fault at +2.4 m/s2. Travel to brake',round(travel,4),'peak',peak,'min decel for total .20m',round(peak**2/(2*(.20-travel)),4),'distance if decel 0.15',round(travel+peak**2/.3,4))
print('Latest hypothetical reaction for +2.4 then 0.30 decel within .20 m',round(1000*stop_time_bound(.30),3),'ms')
# One wheel held or failed. A pure longitudinal external force needs two opposite contact reactions at Y=310.
F=22.2;a=.529/2
for r in table('G42','station'):
 P=float(r['F'])
 RH=P*(.31+a)/(.529)
 same(r['high_wheel_Nm'],RH*.075)
 same(r['opposing_wheel_Nm'],(P-RH)*.075)
print('Stationary single-wheel residual moment at 22.2 N, Y310',round(F*(.310-a),4),'to',round(F*(.310+a),4),'Nm absent another constraint')
print('Optional LS2 at X-354 plus US10 at X298 spans 652 mm regardless of origin. Conditional conflict vs 630 mm. One-scanner base dimensions alone do not prove dual fit.')
print('No friction guarantee, dynamic braking capacity, stop duty, single-fault approval or released speed.')

