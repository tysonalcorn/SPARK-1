"""R57 L32. In report run python3 yaw32.py [L32 directory]. Digital comparisons only."""
import csv, sys
from math import hypot, pi, sqrt, degrees
from pathlib import Path
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path('../L32')
def rows(k):
    data=Path('../L31') if k.endswith('31') and not (root/(k+'.csv')).is_file() else root
    with (data/(k+'.csv')).open() as f:return list(csv.DictReader(f))
def chk(x,y):assert abs(float(x)-float(y))<1e-6,(x,y)
def total(items,k):return sum(float(i[k]) for i in items)

old={r['id']:float(r['g'])/1000 for r in rows('parts31')
     if not r['id'].startswith(('keeper_','cushion_','rail'))}
before={r['id']:r for r in rows('spin31')}
old['P6_cup']=float(before['P6_cup']['kg'])
pieces=rows('pieces32')
assert (len(old),len(pieces))==(80,49)
bore=pi*(37**2-36**2)/4*12*7.85e-6
change=total(pieces,'kg')-sum(old.values())-bore
base={r['id']:float(r['kg']) for r in rows('mass31')}
bare=base['head L31']+change
ctrl=.085
for r,q in zip(rows('heads32'),[change,bare,bare+ctrl,bare+ctrl+base['legacy reserve only']],strict=True):
    chk(r['kg'],q)
print(f'Bare {bare:.6f} kg, with controller trial {bare+ctrl:.6f} kg, change vs L31 {change+ctrl:+.6f} kg.')
moving=[r for k,r in before.items() if k not in old]+[r for r in pieces if r['spin']=='1']
extras=[(.28,15),(.063,55),(.09,60),(.016,155),(.08,90),(.054,50)]
moment=hypot(*(sum(float(r['kg'])*float(r[k]) for r in moving) for k in 'xy'))
acc=hypot(4.5,4.5)*9.81/1000
T=acc*(moment+sum(m*d for m,d in extras))
J=total(moving,'J')+.0000896+sum(m*(d/1000)**2 for m,d in extras)
loads=rows('loads32')
chk(loads[0]['yaw'],moment*acc)
chk(loads[1]['yaw'],T)
print(f'Moving {len(moving)} entries {total(moving,"kg"):.6f} kg before allowances. Disconnected J {J:.8f} kg m2, reserve assist {T:.5f} Nm.')

# For 10 degrees, output brake must dissipate initial kinetic energy plus
# disturbance work over the WHOLE arc, with only the post-delay arc available.
limit=pi/18
def time_ms(angle,w,i,t):return 2000*angle/(sqrt(w*w+2*t*angle/i)+w)
cases=rows('required32')
late=0
for r in cases:
    i=J+.0001229*{'disconnected':0,'R50':50,'R100':100}[r['mode']]**2
    w=float(r['rpm'])*pi/30
    t={'run':1.65,'known':moment*acc,'reserve':T,'prior':19.257,'fault':34}[r['event']]
    dt=float(r['ms'])/1000
    free=w*dt+t*dt*dt/(2*i)
    chk(time_ms(limit,w,i,t),r['zero_delay_10_ms'])
    chk(degrees(free),r['coast_deg'])
    if free>=limit:
        assert not r['required_Nm']
        late+=1
    else:chk((i*w*w/2+t*limit)/(limit-free),r['required_Nm'])
assert len(cases)==525
print(f'{len(cases)} screens, {late} already at or beyond 10 deg at contact.')
for rpm in (.25,.5,1):
    w=rpm*pi/30
    work=J*w*w/2+T*limit
    coast=.04*w+T*.04**2/(2*J)
    ms=time_ms(limit-work/16,w,J,T)
    # Alternative load history, 20 ms reserve then sustained 1.65 Nm
    ang=.02*w+T*.02**2/(2*J)
    energy=J*w*w/2+T*ang+1.65*(limit-ang)
    free=ang+.02*(w+T*.02/J)+1.65*.02**2/(2*J)
    print(f'{rpm:g} rpm, cruise turn {60/rpm:g} s, free 10 deg {time_ms(limit,w,J,T):.3f} ms, latest ideal 16 Nm {ms:.3f} ms. At 40 ms require {work/(limit-coast):.3f} Nm sustained vs {energy/(limit-free):.3f} Nm pulse.')

tools=rows('tools32')
for stage,hit in [('staged bit',0),('late bit',38),('cap approach',0)]:
    subset=[r for r in tools if r['stage']==stage]
    assert len(subset)==38 and sum(int(r['blocks'])>0 for r in subset)==hit
pilot=rows('pilot32')
assert len(pilot)==32 and sum(int(r['blocks'])>0 for r in pilot)==28
print('Tool obstructions 0/38 staged and 38/38 late. Pilot interference 28/32. No release.')
