"""EE43 current head comparison. Keep arithmetic screens separate from acceptance."""
from controlled import *
from math import sqrt,pi
from itertools import product
source,g,d=map(Path,sys.argv[1:])
b=source.read_bytes()
assert hashlib.sha256(b).hexdigest()=='de12d34503d707fd67f1c2b77ffb9f5451e877656cee6fb5276d8765be5d2e86'
z=archive(b)
def rows(tag):return read(z.read(tag+'.csv'))
u=rows('mass')
assert len(u)==715
h=next(x for x in rows('trade')if x['group']=='head')
old=next(x for x in rows('trade')if x['group']=='dry')
captive=.02277121
leads=.063
kg=sum(float(t['g'])for t in u)/1000+leads+captive
assert abs(kg-7.23254)<.0001
gross_dry=float(old['kg'])-float(h['kg'])+kg
dry_moment=float(old['moment_high_kgm_about_300mm'])-float(h['moment_high_kgm_about_300mm'])+leads*.65+captive*.57425
dry_moment+=sum(float(t['g'])*(float(t['bounds'].split()[-1])-300)for t in u)/1e6
b=(g/'hermes.csv').read_bytes()
assert hashlib.sha256(b).hexdigest()=='160507d784da7f8ffca399757b5281a226a1bd91150155b14bf61d218fba8ae5'
check=[t for t in read(b)if t['head']=='L21']
packs['B60']=(2880,12.5,300,175,150)
mass=[]
for t in check:
    k=t['pack']
    just,z0,obj,ext=[float(t[c])for c in ('unallocated_kg','z_mm','carried_kg','additional_control_kg')]
    pk=packs[k][1]
    v=60+gross_dry+just+pk+obj+ext
    m=dry_moment+just*.15+pk*(z0-300)/1000+obj*.630+ext*.2
    combined=300+1000*(m-11.82)/v
    needed=300-1000*m/60
    assert abs(v-float(t['total_kg']))<1e-6 and abs(combined-float(t['z_high']))<1e-5 and abs(needed-float(t['max_base_z']))<1e-5
    mass.append(dict(pack=k,pack_z_mm=z0,L21_kg=kg,other_kg=just,load_kg=obj,incremental_control_kg=ext,
        gross_kg=v,upper_margin_kg=110-v,upper_moment_high_kgm=m,maximum_bare_z=needed,z_if103_mm=combined,
        height_gap_mm=300-combined,additional_cut_at940_kg=max(0,(m-11.82)/.64),relocate_other_to_mm=450-(m-11.82)*1000/just))
write(d,'l21-hermes',mass)
assert len(mass)==84
events=[t for t in read((d/'phase.csv').read_bytes())if t['profile']=='stress']
tau=1.65
i=tau/1.16
cu=3*i*i*2.69
mech=tau*5*2*pi/60
q=next(x for x in rows('motors')if x['part']=='QTR133-25N'and float(x['fraction'])==.25)
assert abs(cu-float(q['coldW']))<1e-5 and abs(tau+float(q['residual_at_1p65_Nm'])-5.8*.25)<1e-5
# Vary ONLY unallocated additional stationary-drive power. No relief for an unqualified actuator.
thermal=[]
for name,ratio,eff in [('cold',1,.90),('hot_sensitivity',1.30,.85)]:
    powered=(cu*ratio+mech)/eff
    for budget in [0.,10.]:
        for subset in ('retained','scan','active','full'):
            wh=on=0
            lowest=42
            for e in events:
                moving=(subset=='full' or subset=='active'and int(e['base_active'])or subset=='scan'and e['phase']in ('moving scan','moving revisit'))
                duration=float(e['seconds'])/3600
                w=float(e['rail_W'])+1
                if moving:
                    on+=duration
                    w+=max(0,powered-budget)
                V=(41.8+sqrt(41.8**2-.6*w))/2
                wh+=duration*w*42/V
                lowest=min(lowest,V)
            thermal.append(dict(duty=subset,winding_case=name,within_existing_W=budget,torque_at_quarter_Nm=5.8*.25,winding_Arms=i,
                assumed_rpm=5,shaft_W=mech,winding_W=cu*ratio,driver_heat_W=powered*(1-eff),drive_input_W=powered,
                on_h=on,additional_Wh_rail=on*max(0,powered-budget),upper_Wh=wh,N60_B60_margin_Wh=1728-wh,min_bus_V=lowest))
write(d,'l21-thermal',thermal)
print('L21 cross-checks',len(mass),'thermal scenarios',len(thermal),'hypotheses only')
