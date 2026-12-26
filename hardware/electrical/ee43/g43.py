"""G43 OEM storage, mass and attended route comparisons. No energy sharing."""
from controlled import *
from itertools import product
from math import sqrt
src,gp,dst=map(Path,sys.argv[1:])
def item(k):return read((dst/(k+'.csv')).read_bytes())
upstream={'locations':'6afacc95c85a0d30696e249a2496fd7d04665647af6d0a7ec946401c76c2a6c3','occupancy':'ae8a531a17f2b5110cfcbf16d4e23e76b095c5b76d4f05982c0316c81df42b47'}
def peer(k):
    b=(gp/(k+'.csv')).read_bytes()
    assert hashlib.sha256(b).hexdigest()==upstream[k]
    return read(b)
locations=peer('locations');occ=peer('occupancy')
st=[]
for x in locations:
    if x['module']!='all':continue
    t=[y for y in occ if y['keepout']==x['keepout']]
    assert len(t)==int(x['box_candidates'])and sum(int(z['flag'])for z in t)==int(x['flagged'])
    st.append(dict(geometry=x['keepout'],count=len(t),overlap=int(x['flagged']),status='provisional'))
write(dst,'g43-occupancy',st)
L=archive(input_bytes(src,'SPARK-1-L20-review.zip'))
parts=[r for r in read(L.read('all-mass.csv'))if not r['role'].startswith('bench')]
M=sum(float(r['g']) for r in parts)/1000
head=[sum(float(r['g'])*float(r[z])for r in parts)/1e6/M for z in ['zmin','zmax']]
assert len(parts)==730 and abs(M-8.5052914)<1e-6
# 110 kg gross is a challenge point. Only use L20 coordinates in this comparison, keep all alternatives separate.
mass=[]
for k,(wh,kg,x,y,z,*_) in packs.items():
    mp=next(r for r in item('mass')if r['case']==k)
    for key,b,cap,frame,deck in [('MP400',70,100,float(mp['plate_screws'])+float(mp['posts'])+2.918093,424),
                                ('Apollo',40,80,0,277),('Hermes',60,50,0,357)]:
        remainder=min(110-b,cap)-M-frame-kg-1.40
        mass.append(dict(pack=k,oem=key,initial=b,challenge=110,retained_reference_only_kg=frame,head_kg=M,
          pack_kg=kg,converter_kg=1.40,whole_partial_kg=b+frame+M+kg+1.4,remaining_to_110=remainder,
          remaining_to_nominal=cap-M-frame-kg-1.4,guarded_center_Z=deck+z/2+3))
write(dst,'comparison-mass',mass)
c=[]
for k,(wh,kg,x,y,z,*_) in packs.items():
    for hZ,deck,lift in product(head,[.277],[0,.05]):
        pZ=deck+z/2000+.003+lift
        # optimistic bound. Converter upright with minimum bottom ventilation on the same plane.
        dZ=deck+.020+.1252/2+lift
        rem=8-M*(hZ-.3)-kg*(pZ-.3)-1.40*(dZ-.3)
        needed=110-40-M-kg-1.4
        for zother in [.4,.5,.65,.8]:
            c.append(dict(pack=k,Zhead=hZ,pack_Z=pZ,converter_Z=dZ,additional_height=lift,used_head_kgm=M*(hZ-.3),
              available_kgm=rem,all_other_Z=zother,allow_other_kg=rem/(zother-.3),mass_to_110=needed,
              Zmax_other_at110=.3+rem/needed,combined_Z_at110=.3+(needed*(zother-.3)-rem)/110,
              Z_base_head_only=(40*.1+M*hZ)/(40+M)))
write(dst,'moment',c)
reference={'Apollo':(24,29.4,45,25,14,24,10,280),'Hermes':(44.8,29.4,62,32,16,48,30,1400)}
oem=[];alloc=[]
for profile in item('totals'):
    p=profile['profile'];a=float(profile['base_active']);hh=float(profile['h']);w=float(profile['peak_W'])
    for base,(v,ah,active,idle,h,rail,amps,limit) in reference.items():
        nominal=v*ah
        for off in ([0]if p=='cell'else [0,55.097692/60]):
            for u,mult,extra in product([.65,.75],[1,1.25,1.5],[0,10]):
                need=(a*active*mult+(hh-off-a)*idle)+extra*(hh-off)
                budget=nominal*u*.8
                oem.append(dict(profile=p,base=base,secured_off_min=off*60,usable=u,active_multiplier=mult,
                  increment_W=extra,active_h=a,remaining_h=hh-off-a,nameplate_Wh=nominal,dispatch_Wh=budget,base_Wh=need,
                  margin_Wh=budget-need,average_other_W_left=(budget-need)/(hh-off),
                  rated_clock_only_min=(h*u*.8-(hh-off))*60,nominal_active_A=active/v))
        alloc.append(dict(profile=p,base=base,nominal_out_V=rail,listed_A=amps,max_power_listed=limit,
          concurrent_assumption_W=active,cap_lo_W=min(limit-active,rail*amps),cap_hi_W=min(limit,rail*amps),
          wanted_for_upper_W=w/.9,requested_port_A=w/.9/rail,
          even_ideal_all_payload_shortfall_Wh=float(profile['rail_Wh'])+hh*active-.60*nominal))
write(dst,'g43-energy',oem);write(dst,'g43-port',alloc)
# Three separate departures from first-floor station, eight rooms per floor.
# One hold. Same 24 unique rooms, six revisits. Return to station after each, all export on last.
hi={r['phase']:r for r in item('phase')if r['profile']=='stress'}
def schedule(j,rev,wait):
    rides=0 if j==0 else 2
    d=2*(8+rev);s=2*rides;more=4 if j else 0
    cross=730/60; seconds={
      'start':180,'localize':300+120*(j>0),'staging corridor':480,'interroom':480,
      'door contact':30*d,'door wait':5*d+20*more,'door path':(4726.852/60-2)*d,
      'door sill':2*d,'pivot':18*d,'moving scan':8*150,'quality check':8*60,
      'car approach':s*(60-cross),'car path':s*(cross-2),'car sill':s*2,'button':s*20,
      'ride and wait':660*rides,'moving revisit':rev*180,
      'restart':30*(d+s+8+rev+rides+2*more+2),'hold':1800*wait,
      'extra contact':more*30,'yield':more*60,'detour':more*30,'retreat':480,
      'review':300,'authorized export':2885.86152*(j==2),'isolate':120}
    return [(n,t, (float(hi[n]['rail_W'])if n in hi else float(hi['interroom']['rail_W'])),
             int(hi[n]['base_active'])if n in hi else 1) for n,t in seconds.items()if t]
def evaluate(s,v0):
    need=0
    for _,t,w,_ in s:
        a=v0-1
        i=2*w/.90/(a+sqrt(a*a-4*.35*w/.90))
        need+=v0*i*t/3600
    return need
plans=[];examples=[]
for x in range(7):
    for y in range(7-x):
        r=[x,y,6-x-y]
        for hold in range(3):
            legs=[schedule(j,n,hold==j) for j,n in enumerate(r)]
            if x==2 and y==2 and hold==2:
                for j,leg in enumerate(legs):
                    for tag,t,w,a in leg:examples.append(dict(floor=j+1,phase=tag,seconds=t,rail_W=w,active=a))
            hr=[sum(t for tag,t,w,a in leg)/3600 for leg in legs]
            act=[sum(t*a for tag,t,w,a in leg)/3600 for leg in legs]
            base_wh=[sum((active*s+idle*(h-s)) for s,h in zip(act,hr))for v,ah,active,idle,*_ in reference.values()]
            for k,(wh,kg,x0,y0,z0,nom,cont,pulse,oc,cut) in packs.items():
                demand=[evaluate(leg,oc)for leg in legs]
                plans.append(dict(pack=k,revisit1=r[0],revisit2=r[1],revisit3=r[2],long_hold_floor=hold+1,
                    powered_min=sum(hr)*60,leg1_Wh=demand[0],leg2_Wh=demand[1],leg3_Wh=demand[2],
                    worst_leg_margin=.6*wh-max(demand),sum_Wh=sum(demand),
                    Apollo_unswapped_Wh=base_wh[0],Hermes_unswapped_Wh=base_wh[1]))
assert len(plans)==672
write(dst,'attended',plans);write(dst,'example',examples)
summary=[]
for k in packs:
    P=[r for r in plans if r['pack']==k]
    b=next(r for r in P if (r['revisit1'],r['revisit2'],r['long_hold_floor'])==(2,2,3))
    summary.append(dict(pack=k,n=len(P),met=sum(r['worst_leg_margin']>=0 for r in P),worst_Wh=min(r['worst_leg_margin']for r in P),
       equal_revisit_late_margin_Wh=b['worst_leg_margin'],best_Wh=max(r['worst_leg_margin']for r in P),powered_min=b['powered_min'],
       Apollo_reference_Wh=b['Apollo_unswapped_Wh'],Hermes_reference_Wh=b['Hermes_unswapped_Wh']))
write(dst,'attended-summary',summary)
