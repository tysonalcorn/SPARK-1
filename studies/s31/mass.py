"""Budget the same unsupported functions as S30. Keep unmodeled guide hardware and reserves."""
from shared import *
# Price and load this revision against the supplied parked geometry only.
# No credit for reducing the caster-guide allocation. Carry all existing reserves.
before={}
orig=donor()
for k,r in ref.items():
    if not omitted(k) or k.endswith('_cartridge'):continue
    if k.startswith('U24_web'):rho=2.70
    elif k.startswith('K29_rail'):rho=2.81
    elif k.endswith('_carrier'):rho=2.70
    elif k.startswith('C30_'):continue
    else:rho=7.85
    center=fmt(orig[k].Center().toTuple())
    group='upper' if k.startswith('U24_web') else 'base'
    before[k]=(rho*float(r['volume_mm3'])*1.e-6,center,group,'removed solid at density '+str(rho))
for r in read(B/'swap.csv'):
    if r['action']=='install' and omitted(r['id']):before[r['id']]=(r['ledger_kg'],r['center'],'upper','C30 change')
delta=[]
def append(k,m,c,scope,basis):
    delta.append(dict(id=k,kg=round(float(m),9),center=c,load_group=scope,basis=basis))
for k in ref:
    if not omitted(k):continue
    if k.endswith('_cartridge'):
        append(k,0,'','base','reserved guide allowance kept in full')
    else:
        m,c,s,b=before[k]
        append(k,-float(m),c,s,b)
for r in read(D/'add.csv'):
    k=r['id']
    append(k,r['kg'],r['center'],'upper'if '_post'in k or k.endswith('_inner')else 'base',r['basis'])
out('changes',delta)
def m(r,wide):return r['kg']*(1.1 if wide and r['kg']>0 else 1)
budget=[]
for r in read(B/'budget.csv'):
    wide=r['tier']=='wide'
    sub=[m(s,wide)for s in delta]
    add=sum(max(v,0)for v in sub)
    rem=-sum(min(v,0)for v in sub)
    budget.append(dict(tier=r['tier'],base=r['base'],scope=r['scope'],S30_kg=r['total_kg'],debit=round(rem,6),new_mass=round(add,6),total_kg=round(float(r['total_kg'])+add-rem,6)))
out('budget',budget)
print('retire',rem,'add',sum(max(r['kg'],0)for r in delta),'nom',budget[1]['total_kg'],'wide',budget[-2]['total_kg'],'maximum',budget[-1]['total_kg'])
states=[]
for r in read(B/'supported.csv'):
    wide=r['tier']=='wide'
    m0=float(r['S30_kg'])
    dm=0;mr=m0*np.array([float(r[t])for t in ('x_mm','y_mm','z_mm')])
    for item in delta:
        if item['load_group']!='upper':continue
        weight=m(item,wide)
        dm+=weight
        mr+=weight*np.fromstring(item['center'],sep=' ')
    x,y,z=mr/(m0+dm)
    states.append(dict(tier=r['tier'],removed_kg=r['removed_kg'],original_kg=m0,S31_kg=round(m0+dm,7),x_mm=round(x,7),y_mm=round(y,7),z_mm=round(z,7)))
out('states',states)
print(states[-2])
