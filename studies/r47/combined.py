"""R47. Standard library review. Run from package root."""
import csv,math,io,zipfile,hashlib
from pathlib import Path
from itertools import product
from decimal import Decimal
def rows(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def save(name,cols,data):
 with open(name+'.csv','w',newline='')as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(cols.split()+['release'])
  for line in data:w.writerow(list(line)+[0])
def close(a,b,eps=.00002):assert abs(float(a)-float(b))<eps,(a,b)
def read(id,sha):
 b=(Path('inputs')/('SPARK-1-'+id+('-frozen.zip' if id=='G43' else '-review.zip'))).read_bytes()
 assert hashlib.sha256(b).hexdigest()==sha
 return zipfile.ZipFile(io.BytesIO(b))
L=read('L21','de12d34503d707fd67f1c2b77ffb9f5451e877656cee6fb5276d8765be5d2e86')
S=read('S43','94911cacd9a7b1d2027795a913846b2deddafdb30c5b169dba3c88804083cc8f')
G=read('G43','ac8ea8e0e717e01f552190f4a90d2317de55952029eaefe1f9ec0bf8b71cbfcd')
E=read('EE43','ff3777b0500dd7bb2b40d995f6ae8af771b0be5f62dca42b52302f97fc488cce')
ls=[('S43.zip','coexistence.zip'),('S43.csv','spine-index.csv'),('upper.csv','upper.csv'),('paired.csv','paired-index.csv')]
lg=[('G43.csv','locations.csv'),('installed.csv','installed.csv'),('installed_balance.csv','installed_balance.csv'),('budget.csv','budget.csv')]
matches=[]
for z,k,pairs in [(S,'s43',ls),(G,'g43',lg)]:
 for a,b in pairs:
  src=L.read(a)
  d=z.read('studies/'+k+'/results/'+b)
  matches.append((a,k,b,src==d,hashlib.sha256(d).hexdigest()))
save('interface','L21_name package peer_source exact SHA256',matches)
print('L21 exact interface matches',sum(t[3] for t in matches),'of',len(matches))
def l(name):return rows(L.read(name+'.csv'))
def g(name):return rows(G.read('studies/g43/results/'+name+'.csv'))
def e(name):return rows(E.read('hardware/electrical/ee43/results/'+name+'.csv'))
ledger=rows(Path('zledger.csv').read_bytes())
M=sum(float(t['mass_kg'])for t in ledger)
mom=[sum(float(t['mass_kg'])*(float(t[k])-300)/1000 for t in ledger)for k in ('old_min','old_max','new_min','new_max')]
n=sum(float(r['g'])for r in l('mass'))/1000+sum(float(r['grams'])for r in l('upper')if r['category']=='post fasteners')/1000+.063
old=sum(float(r['g'])for r in l('L20')if not r['role'].startswith('bench'))/1000
paired=sum(float(r['grams'])for r in l('upper'))/1000
bench=sum(Decimal(t['extended'])for t in l('delta') if t['scope']=='bench' and t['extended']!='TBD')
print('L20, S43 paired, L21 with leads, L20-to-L21 delta, short of 3.50 kg objective',old,paired,n,old-n,3.5-(old-n))
print('Desk priced subset only USD',bench)
F=5.5*4.5*9.80665
Fr=F*math.sqrt(2)
overturn=Fr*(1.0865-.8989+.05)
yaw=2*.05*F
fs=27700/(3*(Fr+2*overturn/.0875+.44*F))
close(fs,3.98988)
print('Bearing static, adverse yaw Nm and motor peak shortfall',fs,yaw,yaw-7.4)
bats={'N60':16.6,'N50':13.8,'N40':11.1,'B60':12.5}
def scenario(p,z,m,obj,ctrl):
 mass=60+M+bats[p]+m+obj+ctrl
 return mass,[v+bats[p]*(z-300)/1000+.15*m+.63*obj+.2*ctrl for v in mom]
def Z(kg,J):return 300+1000*(J-11.82)/kg
for t in e('l21-hermes'):
 mass,js=scenario(t['pack'],*[float(t[k])for k in ('pack_z_mm','other_kg','load_kg','incremental_control_kg')])
 close(mass,t['gross_kg']);close(js[1],t['upper_moment_high_kgm']);close(Z(mass,js[1]),t['z_if103_mm'])
full=[r for r in g('hermes') if r['head']=='L21']
for t in full:
 mass,js=scenario(t['pack'],*[float(t[k])for k in ('z_mm','unallocated_kg','carried_kg','additional_control_kg')])
 close(mass,t['total_kg']);close(js[0],t['low_kgm']);close(js[1],t['high_kgm']);close(Z(mass,js[1]),t['z_high'])
for t in l('hermes'):
 mass,js=scenario(t['pack'],*[float(t[k])for k in ('bay_z','open_kg','load')],0)
 close(mass,t['gross']);close(js[1],t['upper_moment']);close(300-1000*js[1]/60,t['required_baseZ_max'])
print('Recalculated L21, G43 and EE43 rows',len(l('hermes')),len(full),len(e('l21-hermes')))
record=[]
for p,m,obj,ctrl in product(bats,[10,15],[0,.5],[0,1,2]):
 kg,j=scenario(p,460,m,obj,ctrl)
 record.append((p,m,obj,ctrl,kg,*(Z(kg,s)for s in j),300-1000*j[1]/60,300-1000*j[3]/60,(j[3]-11.82)/.64,460-1000*(j[3]-11.82)/bats[p]))
 if (m,obj,ctrl)==(10,.5,0):print(p,'gross, old and refined CG bounds, max base Z, reduction at 940, pack target',*[round(v,4) for v in record[-1][4:]])
save('revised','pack open_kg carried_kg extra_control_kg gross_kg old_lo_mm old_hi_mm refined_lo_mm refined_hi_mm old_base_max_mm refined_base_max_mm refined_extra_remove_at940_kg refined_pack_max_z_mm',record)
for r in g('mount'):
 kg,j=scenario(r['pack'],460,float(r['open_kg']),.5,float(r['ctrl_kg']))
 h=float(r['interface_mm'])/1000
 f,z,a=map(float,[r['external_force_N'],r['force_height_m'],r['acc_m_s2']])
 bend=1.5*(.05*9.80665*(kg-60)+f*(z-h)+a*(j[1]-(kg-60)*(h-.3)))
 close(bend,r['bending_1p5_Nm'])
 close(1.5*f*.31,r['yaw_1p5_Nm'])
 close(1.5*9.80665*(kg-60),r['downward_1p5_N'])
for r in g('restraint'):
 f=float(r['comparison_kg'])*9.80665*float(r['accel_in_g'])*(1+float(r['initial_play'])/float(r['stop']))
 close(f,r['one_shoulder_N'],.0001)
 close(32*f*25/(math.pi*4.77**3),r['bending_proxy_MPa'],.001)
print('Mount force cases',len(g('mount')),'fixture arrest cases',len(g('restraint')))
ref=next(x for x in e('narrow-space')if x['scene']=='tray' and x['case']=='B60L_3')
observed={x['lower_part']for x in rows(Path('bayhits.csv').read_bytes()) if x['test']=='B60reference+3_X0'}
assert observed.issuperset(set(ref['obstacles'].split()))
print('Extra B60L_3 blocked objects on integrated lower CAD',sorted(observed-set(ref['obstacles'].split())))
# Independent grouped duty, no powered test.
def phases():
 p=132.722353/.90+21
 export=(848*480*4*15+160000+20000)*1.15*(24*210+6*180)/60e6
 return [('active',24*60+18*60+3*180+480,p),
 ('scan',24*150+6*180,p+20/.9),
 ('active',60*(30+4726.852/60)+100*3,p+14/.9+117.888589),
 ('idle',300+5*60+60*24+820*3+1800+300,p),
 ('active',30*(3*30+7*3),241),('active',180,171),('idle',export+120,81)]
def drive(torque,hot):
 return (3*(torque/1.16)**2*2.69*(1.3 if hot else 1)+torque*math.pi/6)/(.85 if hot else .90)
def consumption(add,scenario):
 wh=0;v=42
 for tag,d,t in phases():
  extra=add if tag==scenario or scenario=='full' or (tag=='scan'and scenario=='active') else 0
  u=(41.8+math.sqrt(41.8**2-4*.15*(t+extra)))/2
  wh+=42*(t+extra)*d/(3600*u);v=min(u,v)
 return wh,v
for r in e('l21-thermal'):
 w=drive(1.65,r['winding_case']!='cold')
 close(w,r['drive_input_W'])
 wh,v=consumption(max(0,w-float(r['within_existing_W'])),r['duty'])
 close(wh,r['upper_Wh']);close(v,r['min_bus_V'])
print('Thermal comparisons',len(e('l21-thermal')))
out=[]
for tau,hot,capacity in product([1.65,1.75],[False,True],[2880,2815]):
 w=drive(tau,hot)
 quiet=consumption(0,'retained')[0]
 scan=consumption(w,'scan')[0]
 active,v=consumption(w,'active')
 share=(capacity*.60-quiet)/(active-quiet)
 lo,hi=0,w
 for _ in range(55):
  mid=(lo+hi)/2
  if consumption(mid,'active')[0]>.60*capacity:hi=mid
  else:lo=mid
 out.append((tau,int(hot),capacity,w,.60*capacity-scan,.60*capacity-active,v,share,lo,w-lo))
 if tau==1.65:print('Yaw',int(hot),capacity,'scan, active, V min, fraction, allowance, savings',*[round(x,3)for x in out[-1][4:]])
save('yaw','Nm hot nominal_Wh incremental_W scan_margin_Wh active_margin_Wh active_min_V uniform_on_fraction max_incremental_active_W cut_needed_W',out)
print('All zero release. No physical inference.')

# Reconstruct the G43 tolerance stack and the S43/L21 supplement.
radial=[];headroom=[]
for t in g('keeper'):
 a,h,diam,bore,axis,rail,collar,raised=map(float,[t[k]for k in ('tilt','shoulder','screw','bore','axis','rail','collar','raised_surface')])
 theta=math.radians(a)
 dr=(bore-diam/math.cos(theta))*.5-rail*math.tan(theta)-axis
 dz=h*math.cos(theta)-rail-collar-raised-8.2*math.sin(theta)
 close(dr,t['radial']);close(dz,t['min_z'])
 close(min(dr,dz)>0,t['positive'])
 radial.append([axis,dr,dz,a]);headroom.append(dr+axis)
print('Keeper count, bind, min radial at .20, .38, min height and worst axis error ceiling',len(radial),sum(min(a[1:3])<=0 for a in radial),*(min(r[1]for r in radial if r[0]==b)for b in [.20,.38]),min(r[2] for r in radial),min(headroom))
print('Allow 0.10 radial reserve, axis error budget',min(headroom)-.1)
A=zipfile.ZipFile(Path('inputs/SPARK-1-S43-L21-review.zip'))
for t in rows(A.read('manual-budget.csv')):
 p=t['pack'];z=float(t['Z'])
 actual,j=scenario(p,z,10,float(t['objective']),0)
 extra=float(t['increment'])
 eJ=j[1]+extra*(float(t['Zextra'])-300)/1000
 close(Z(actual+extra,eJ),t['Zsystem'],.0002)
 close(actual+extra,t['gross'],.0002)
print('S43 addendum manual budget rows',len(rows(A.read('manual-budget.csv'))))
# Smallest admissible nominal plate error before coating and distortion. 75 mm square and maximum 10.22 head.
for ang in [.1,.25]:
 swing=2*math.hypot(37.5,37.5)*math.sin(math.radians(ang/2))
 print('Fixture clock deg, sweep mm, margin at dx .15 + .1 hole budget:',ang,swing,.39-.15-.1-swing)

