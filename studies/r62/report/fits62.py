# SPDX-License-Identifier: MIT
"""Geometry and operating-envelope checks on standalone study tables, no hardware."""
from pathlib import Path
import csv,math,sys,itertools
E,S=map(Path,sys.argv[1:])
def read(f):
 with open(f,encoding='utf8')as fp:return list(csv.DictReader(fp))
def one(table,**cols):
 row,=[r for r in table if all(r[k]==v for k,v in cols.items())];return row
def num(r,k):return float(r[k])
def close(a,b):assert abs(a-b)<1.e-5,(a,b)
def e(k):return read(E/(k+'.csv'))
def sl(k):return read(S/(k+'.csv'))
pack={r['id']:list(map(float,r['bounds'].split())) for r in e('insert60')}
p=pack['VARTA']
side=[]
for k,b in pack.items():
 if k.startswith('V_side'):
  side.append(min(b[4],p[4])-max(b[1],p[1]))
assert sorted(side)==[-2,-2,0,0]
print('D200 V1 signed side-stop engagement Y mm',sorted(side),'rise to hard stop mm',pack['V_upper_stop155'][2]-p[5])
t=one(e('first'),code='TU')
print('Separate initial TU case conflicts',t['hits'])
o=[r for r in e('OEM_hits')if r['code'].startswith('raised_')]
terminal=sum(num(r,'volume')for r in o if r['code']=='raised_V_top_space')
print('M56 V1 terminal volume deficit',terminal,'mm3, post conflicts',sum(r['code']!='raised_V_top_space' for r in o))
assert terminal==52576 and len(o)==6
z=one(e('peaks'),pack='V2',host='G58_70',case='element_lost',open_V='46',ohm='0.1')
v=num(z,'open_V');r=num(z,'ohm');w=num(z,'U_W')+num(z,'D_W')
bus=.5*(v+math.sqrt(v*v-4*r*w));current=w/bus
close(bus,num(z,'load_V'));close(current,num(z,'A'))
print('EE60 inherited G58_70 element lost, %.2f W, %.3f V, %.3f A'%(w,bus,current))
print('At 46 V open, 0.1 ohm, 31 A continuous ceiling delivers %.1f W, minimum load shed %.1f W before margin.'%(31*(v-31*r),w-31*(v-31*r)))
for m in [8,18]:
 u=one(e('M56_accessory'),ctl=str(m),route='survey',accessory_eta='0.9',traction_mean_assumption_W='150')
 cap=(num(u,'aux_net_Wh')/.90+150*num(u,'hours'))/.544
 close(cap,num(u,'minimum_nameplate_Wh'))
 levels=[num(y,'minutes')for y in e('M56_docks')if y['controls']==str(m) and y['OEM_W_assumed']=='150'and y['OEM_net_recharge_W_assumed']=='500']
 print(f'Presentation only: {m} W controls. Single OEM nameplate {cap:.1f} Wh. Separate V1 and OEM docks {min(levels):.1f} to {max(levels):.1f} minutes hypothetical.')
# S57 gauge aperture tests. At each height find longest free arc of radial rays
# and count obstruction of forward and rear windows centered on the OEM gauge.
a=sl('apertures')
for h in sorted({float(r['z'])for r in a}):
 rays=[int(r['masked'])for r in a if float(r['z'])==h]
 assert len(rays)==720
 best=max([sum(1 for _ in g)for w,g in itertools.groupby(rays*2) if not w]or[0])
 blocked=[sum(rays[k] for k in range(d-60,d+61))for d in (0,360)]
 print('S57 z %5.1f mm masked %3d/720 longest sampled opening %.1f deg, forward/rear +/-30 deg masked %d/%d of 121'%(h,sum(rays),min(720,best)/2,*blocked))
for r in sl('packaging'):
 if r['projection'] in ['100M','100M_plus2Z','100M_top25','ARan','HBOT20P','dock_axis_-1','dock_axis_1','travel_box_plus3']:
  print('S57',r['projection'],r['clashes'],'hits')
errors=sl('pin_errors')
for t in sorted({float(x['shift_x_mm']) for x in errors}):
 bad=sum(1 for x in errors if float(x['shift_x_mm'])==t and float(x['collision_mm3'])>.0001)
 print('S57 %.2f mm pin X error, %d/8 upright hits'%(t,bad))
print('Lateral motion on post center at 135 mm, 0.04 deg skew %.5f mm, ideal radial allowance %.3f mm'%(135*math.sin(math.radians(.04)),(8.15-8)/2))
print('S57 sleeve area equivalent full-wrap length range %.3f to %.3f mm'%(min(num(i,'equiv_wrap_mm') for i in sl('sleeves')),max(num(i,'equiv_wrap_mm') for i in sl('sleeves'))))
print('Late tools blocked',len({i['target'] for i in sl('interferences') if i['stage']=='late'}))

for stage in ('seated','bench','late'):
 d=[v for v in sl('contacts') if v['stage']==stage]
 print(stage,'recorded nearby pairs',len(d),'nonzero overlaps',sum(num(v,'mm3')>1.e-5 for v in d))
assert not any(num(v,'mm3')>1.e-5 for v in sl('contacts') if v['stage']!='late')
