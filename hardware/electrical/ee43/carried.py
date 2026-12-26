"""Cross-check the independent mass ledger and two-visit comparison. No device interface."""
from controlled import *
from itertools import product
from math import sqrt
q,d=map(Path,sys.argv[1:])
b=q.read_bytes()
assert hashlib.sha256(b).hexdigest()=='86865a1c56de8f96034d85bc94e3365fac0d0888d62898b3a07dd224ae390d05'
z=archive(b)
r=read(z.read('moments.csv'))
assert len(r)==1100
dry=sum(float(a['mass_kg'])for a in r)
mb=sum((float(a['high_z_mm'])/1000-.30)*float(a['mass_kg'])for a in r)
assert abs(dry-19.964782)<1e-6 and abs(mb-9.9735222)<1e-6
# The 10 or 15 kg budget must include all unresolved hardware. Z460 is a target only.
design=dict(N40=(11.1,300,171,144),N60=(16.6,313,247,148),B60=(12.5,300,175,150))
rows=[]
for k,(mass,x,y,h)in design.items():
    for pz,other,reduction,carry in product((460,480+h/2,480+x/2),(10,15),(0,3.5),(0,.5)):
        gross=60+dry+mass+other-reduction+carry
        moment=mb+mass*(pz/1000-.3)+other*.15+carry*.63-reduction*.64
        rows.append(dict(pack=k,case_center_mm=pz,case_bottom_if_flat_mm=pz-h/2,case_bottom_if_tall_mm=pz-x/2,
            dry_kg=dry,other_kg=other,remove_at_940_kg=reduction,carried_at_930_kg=carry,gross_kg=gross,upper_kg=gross-60,
            margin_to_50kg_or_110gross=110-gross,high_moment_kgm=moment,base_z_ceiling_mm=300-1000*moment/60,
            combined_z_for_base100=300+(moment-12)*1000/gross,more_to_remove_at_940=max(0,(moment-12)/.64)))
write(d,'hermes-carry',rows)
power={a['phase']:float(a['rail_W'])for a in read((d/'phase.csv').read_bytes())if a['profile']=='stress'}
# 12 unique rooms per outing. Two rides per outing. The 30 min delay is paid once.
def leg(j,rev,delay):
    n=12+rev
    seg=[('start',180,1),('localize',300+120*j,0),('interroom',720+36*n+360+480+480,1),
         ('moving scan',1800+180*rev,1),('door path',2*n*4726.852/60,1),
         ('door wait',10*n+720+1640+1800*delay+300,0),('door contact',60*n+200,1),
         ('restart',30*(3*n+16),1),('isolate',120+2885.86152*j,0)]
    return [(power[tag],s,active) for tag,s,active in seg]
def loss(events,r,drop,aux,eff):
    wh=out=heat=amps=0.
    low=42
    for w,s,a in events:
        demand=w/eff+aux
        i=2*demand/((42-drop)+sqrt((42-drop)**2-4*r*demand))
        wh+=42*i*s/3600
        out+=w*s/3600
        low=min(low,42-drop-i*r)
        heat=max(heat,42*i-w)
        amps=max(amps,i)
    return wh,low,wh-out,heat,amps
reference=read(z.read('split.csv'))
assert len(reference)==28
paired=[]
for first,held in product(range(7),(0,1)):
    legs=[leg(0,first,held),leg(1,6-first,1-held)]
    active=sum(t*a for v in legs for _,t,a in v)/3600
    elapsed=sum(t for v in legs for _,t,a in v)/3600
    for desc,R,drop,aux,eff in [('target',.15,.2,1,1),('inherited',.35,1,0,1),('regulated',.35,1,0,.90)]:
        e=[loss(v,R,drop,aux,eff)for v in legs]
        lo=min(w[1]for w in e)
        balance=.6*1920-max(w[0]for w in e)
        if desc!='regulated':
            original=next(t for t in reference if int(t['first_revisits'])==first and int(t['first_extra_wait'])==held and int(t['target_losses'])==(desc=='target'))
            assert abs(balance-float(original['worst_N40_margin_Wh']))<1e-5
            assert abs(lo-float(original['min_V']))<1e-5
            assert abs(elapsed*60-float(original['elapsed_min']))<1e-5
        paired.append(dict(case=desc,first_revisits=first,first_delay=held,total_min=elapsed*60,base_active_h=active,
            upper1_Wh=e[0][0],upper2_Wh=e[1][0],upper_margin_Wh=balance,upper_voltage_min=lo,
            total_path_loss_Wh=sum(w[2]for w in e),max_loss_W=max(w[3]for w in e),max_A=max(w[4]for w in e),
            Hermes_reference_margin_Wh=.6*44.8*29.4-active*62-(elapsed-active)*32,
            Hermes_continuous62_margin_Wh=.6*44.8*29.4-elapsed*62,
            Hermes_adverse_margin_Wh=.6*44.8*29.4-active*93-(elapsed-active)*32-10*elapsed))
write(d,'hermes-split',paired)
# The stress rail never powers the vehicle. Separate voltage and dissipation comparisons.
stress=[(power[a['phase']],float(a['seconds']),int(a['base_active'])) for a in read((d/'phase.csv').read_bytes())if a['profile']=='stress']
thermal=[]
for k,(kg,x,y,h) in design.items():
    for desc,R,drop,aux,eff in [('target',.15,.2,1,1),('inherited',.35,1,0,1),('regulated',.35,1,0,.90)]:
        wh,lo,heat,peak,i=loss(stress,R,drop,aux,eff)
        thermal.append(dict(pack=k,case=desc,x_mm=x,y_mm=y,z_mm=h,kg=kg,litres=x*y*h/1e6,
            dispatch_Wh=1152 if k=='N40'else 1728,full_margin_Wh=(1152 if k=='N40'else 1728)-wh,
            bus_min_V=lo,peak_A=i,avg_total_loss_W=heat*3600/sum(s for _,s,a in stress),
            peak_path_loss_W=peak,peak_I2R_W=i*i*R,peak_series_drop_W=i*drop,peak_aux_W=aux,peak_DCDC_loss_W=300.9134257*(1/eff-1)))
write(d,'hermes-thermal',thermal)
print('R46 mass, 28 independent split margins and bus boundaries checked. No release.')
