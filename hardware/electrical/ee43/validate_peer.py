"""Reconcile G43 provisional drive clocks against the phase table and bound a smaller separate pack."""
from controlled import *
from itertools import product
from math import sqrt
source,folder=map(Path,sys.argv[1:])
def readback(name):return read((folder/(name+'.csv')).read_bytes())
def file(name,digest):
    b=(source/(name+'.csv')).read_bytes()
    assert hashlib.sha256(b).hexdigest()==digest
    return read(b)
shared=file('energy','dc181585ffe473bf073d3fef09566ea9496be404f573b80828884a7050336b90')
lines=readback('phase')
ids={'Apollo2':(24,29.4,45,25,14,24,10,280),'Hermes48':(44.8,29.4,62,32,16,48,30,1400)}
out=[]
for row in shared:
    if row['base'] not in ids:continue
    v,ah,w,idle,h,port,I,total=ids[row['base']]
    ph=row['profile']
    seq=[x for x in lines if x['profile']==ph]
    factor,eff,use=map(float,[row['move_factor'],row['eff'],row['usable']])
    rail=base=active=secs=0;worst=1e8;over=0
    for step in seq:
        a=int(step['base_active'])
        t=float(step['seconds'])
        load=float(step['rail_W'])
        draw=w*factor if a else idle
        base+=draw*t/3600
        rail+=load*t/3600
        secs+=t
        active+=t*a
        margin=min(port*I,total-draw)-load/eff
        worst=min(worst,margin)
        if margin<0:over+=t
    budget=v*ah*use*.8
    headroom=budget-base
    calc=dict(h=secs/3600,active_h=active/3600,rail_load_Wh=rail,base_demand=base,
       available_Wh=budget,split_base_margin=headroom,shared_margin=headroom-rail/eff,
       shared_interface_residual_W=worst,over_seconds=over)
    residual=max(abs(x-float(row[k])) for k,x in calc.items())
    assert residual<1e-5,(row,residual)
    out.append(dict(base=row['base'],profile=ph,factor=factor,usable=use,eff=eff,**calc,largest_discrepancy=residual))
assert len(out)==64
write(folder,'crosscheck',out)
# Design envelope only. Exclude any borrowing between the batteries. Keep all infrastructure loads live.
targets=[]
for part in packs:
    wh,kg,x,y,z,nom,cont,pulse,oc,cut=packs[part]
    for profile in ['cell','stress']:
        full=[(float(t['seconds']),float(t['rail_W']))for t in lines if t['profile']==profile]
        for eta,R in product((.85,.90,.92),(.15,.35)):
            root=lambda w: 2*w/eta/(oc-1+sqrt((oc-1)**2-4*R*w/eta))
            energy=lambda w:sum(oc*root(max(0,u-w))*s/3600 for s,u in full)
            lo=0;hi=max(w for _,w in full)
            for i in range(45):
                mid=(lo+hi)/2
                if energy(mid)<=wh*.60:hi=mid
                else:lo=mid
            targets.append(dict(pack=part,profile=profile,eta=eta,R=R,extra_vs_5kg_including_converter=kg+1.4-5,
                high_power_margin_Wh=wh*.60-energy(0),Wh_needed_to_meet_dispatch=energy(0)/.6,
                constant_saved_rail_W_needed=hi,lowest_rail_W=min(w for _,w in full),
                savings_in_every_phase_possible=int(hi<min(w for _,w in full)),eta_min_no_path_loss=sum(t*w/3600 for t,w in full)/(.60*wh)))
write(folder,'required',targets)
