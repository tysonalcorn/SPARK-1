"""Independent dimensional/force balance and compatibility screens. Digital evidence only."""
from packet import *
import math
from itertools import product
from decimal import Decimal
G=9.80665
# Independent G41 model under a horizontal step load. Solve integral equilibrium.
I=38.1**4/12
K=3*69000*I/680**3
def root(f,gap,k):
 lo,hi=0,30
 for n in range(65):
  u=(lo+hi)/2
  if k*u*u/2>f*(gap+u):hi=u
  else:lo=u
 return k*hi
for v in gt('portal'):
 val=root(float(v['push']),float(v['gap']),int(v['n'])*K)
 assert abs(val-float(v['peak_N']))<1e-5
peak=root(100,2,K)
proof=20.1*970
worst=math.hypot(.5*proof+peak*680/20,math.sqrt(3)*peak)
print('G41',len(gt('portal')),'portal screens, 1 column peak N',peak,'one M6 50% proof, no extra pry N',worst,'overload N',worst-proof)
# Conditional largest gap under that same assumption. No preload recommendation.
lo,hi=0,5
for _ in range(50):
 mid=(lo+hi)/2
 F=root(100,mid,K)
 if math.hypot(.5*proof+F*34,math.sqrt(3)*F)>proof:hi=mid
 else:lo=mid
print('At isolated proof only under that local model, gap mm',lo,'no reserve. No rating.')
# Whole loss of one X row in one six-bolt side rail. Vertical reactions at remaining X no longer give a couple.
print('Whole side rail X-row loss at peak needs independent reaction of at least',peak*(865-162.6)/1000,'Nm before vertical load. No other contact credited.')
mass=sum(float(r['proxy_g'])for r in gt('stock'))+sum(float(r['proxy_g'])for r in gt('foot-mass'))
stock=rows(g('comparison.csv'))
partial=Decimal(0)
for r in stock:
 if r['extended_usd']=='TBD':continue
 assert Decimal(r['buy'])*Decimal(r['unit_usd'])==Decimal(r['extended_usd'])
 partial+=Decimal(r['extended_usd'])
print('G41 separate fixture mass proxy kg',mass/1000,'partial USD',partial,'unpriced lines',sum(r['unit_usd']=='TBD' for r in stock))
# G41 flat and step. With both contacts on one side unbraked, their longitudinal capacity is zero (flat)
# or negative (free edge contact). A positive demand on that side refutes joint force / yaw balance.
full=[r for r in gt('four-stop')if r['fault']=='one side']
required=[]
for row in full:
 m,d,y,hand,side=map(float,(row['m'],row['contact'],row['y'],row['hand'],row['side']))
 P=m*(.3+.02*G)+d
 M=P*y+.31*d*hand
 required.append((P+side*M/.238)/2)
 assert required[-1]>0 and int(row['feasible'])==0
print('G41 both brakes lost on one side, positive force needed for yaw balance in all',len(full),'min N',min(required))
print('50 mm lateral flat, no contact',sum(r['lip_mm']=='0'and r['y']=='0.05' and r['contact']=='0'for r in full))
# No-slip bound solved by bisection using one active light wheel and 3 high passive brakes.
caps=[];minimum=[]
for row in gt('passive-window'):
 m,y,x,z,k=map(float,[row[a]for a in ('m','y','x','z','k')])
 lo,hi=0,10
 for _ in range(60):
  u=(lo+hi)/2
  braking=1.15*u/.09
  normal=(m*G*(1-x/.2-y/.238+k)-3*braking*z/.2)/4
  if braking>.35*normal:hi=u
  else:lo=u
 caps.append((lo,m,x,y,z,k));minimum.append(m*(.3+.02*G)*.09/(3*.85))
 assert abs(lo-float(row['no_slip_ceiling']))<1e-6 and abs(minimum[-1]-float(row['constant_floor']))<1e-6
print('G41 common minimum nominal Nm',max(minimum),'light Y50 ceiling',min(r for r in caps if r[3]==.05),'Y80',min(caps))
# L19 IKO. Moment envelope combines the adverse horizontal resultant and axial eccentricity.
for r in rows(l('bearing.csv')):
 n=1 if float(r['Fr_N'])<300 else 2
 A=5.5*G*4.5;R=A*math.sqrt(n)
 lever=1086.5-float(r['datum_z'])
 E=R+2*(R*lever+A*50)/65
 P=E+.44*A
 safety=20900/(P*float(r['fw']))
 assert abs(P-float(r['P0r_N']))<.001 and abs(safety-float(r['fs']))<.0001
print('L19 worst P0r',P,'fs with fw=3',safety,'sensitivity fw for fs=3',20900/(3*P))
print('At fixed radial/axial loading, max lever for fs=3 fw=3 mm',((20900/9-.44*A-R)*65/2-A*50)/R,'current',lever)
