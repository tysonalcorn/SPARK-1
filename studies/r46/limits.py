"""Model coupled payload-energy, center clearance and mass constraints, digital evidence only."""
from verify import *
from math import sqrt
from contextlib import redirect_stdout
with redirect_stdout(io.StringIO()):
 from power.check import load
upper=rows(get('S42').read('BOM.csv'))
joint={'E-G-W':.380,'E-G-E':.800,'E-G-S':1.170}
increment=sum(joint[r['line_id']]*int(r['quantity'])for r in upper if r['line_id']in joint)
assert abs(increment-2.35)<1e-9
print('Three bare historical actuator candidates kg',round(increment,3))
for row in rows(Path('mass.csv').read_bytes()):
 print(row['pack'],'gross incl joints',round(float(row['partial_kg'])+increment,3),'kg left at 110 kg',round(float(row['rest_to_110_kg'])-increment,3))
for profile in ('high','combined'):
 cases=[r for r in table('EE42','overlap') if r['profile']==profile]
 for pack in ('N50','N60'):
  energy=[r for r in cases if float(r[pack+'_margin'])>=0]
  print(profile,pack,len(energy),'of',len(cases),'nonnegative energy, of those',sum(float(r['loaded_V'])>=40 for r in energy),'clear 40 V')
def model(profile,extra,R,rolling,fraction):
 # Alternate loss target uses 0.2 V drop and 1 W constant auxiliary load
 wh=0;minimum=42
 for key,t,w in load(profile):
  if not t:continue
  demand=w+1+extra+(20/.9 if rolling and key=='rolling scan' else 0)
  on=fraction if key=='passing door' else 0
  for share,load_w in [(1-on,demand),(on,demand+14/.9+117.888589)]:
   if not share:continue
   terminal=(41.8+sqrt(41.8**2-4*R*load_w))/2
   wh+=42*load_w/terminal*(share*t/3600)
   minimum=min(minimum,terminal)
 return wh,minimum
out=[['profile','extra_W','R_ohm','scan_uplift','door_peak_fraction','payload_Wh','min_V','N50_margin','N60_margin','release']]
for row in table('EE42','loss_target'):
 profile=row['profile'];extra=float(row['extra_W']);R=float(row['R'])
 wh,v=model(profile,extra,R,False,0)
 assert abs(wh-float(row['Wh']))<.00001 and abs(v-float(row['min_V']))<.00001
 for scan in (0,1):
  for share in (0,.25,.5,1):
   wh,v=model(profile,extra,R,scan,share)
   out.append([profile,extra,R,scan,share,wh,v,1440-wh,1728-wh,0])
   if profile=='high'and R==.15 and share in (0,1):
    print('High +',extra,'W, low loss. scan',scan,'door share',share,'Wh',round(wh,2),'V',round(v,3),'N50 margin',round(1440-wh,2),'N60',round(1728-wh,2))
  if profile=='high'and R==.15:
   base=model(profile,extra,R,scan,0)[0]
   slope=model(profile,extra,R,scan,1)[0]-base
   print('N50 door headroom as fraction of passing interval, unclipped',round((1440-base)/slope,4))
write('joint_duty.csv',out)
print('No credit for OEM motion energy. No measured profile or charge or contact claim.')

