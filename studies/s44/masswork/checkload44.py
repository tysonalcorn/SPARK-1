# SPDX-License-Identifier: MIT
"""Read-back audit of current S44 loading tables, using the same cwd as load44.py."""
import csv,sys,hashlib
from pathlib import Path
p=Path(__file__).resolve().parent
def data(n):
    a=list(csv.DictReader((p/(n+'.csv')).open()))
    assert all(r['release']=='0' for r in a)
    return a
for r in data('load-inputs44'):
    n=r['name']
    f=Path(n) if n in ('base.py','model.py') else Path(sys.argv[1]) if n.endswith('.zip') else p/n
    assert r['sha256']==hashlib.sha256(f.read_bytes()).hexdigest(),n
a=data('installed44');g=data('growth44');m=data('retired44')
assert len(a)==len(set(r['id']for r in a))
assert len([r for r in a if r['source']=='retained'])+len(m)==1962
assert not set(r['id']for r in a)&set(r['id']for r in m)
assert len([r for r in a if r['module']=='L21'])==722
assert sum(r['id']=='B60_volume'for r in a)==1
assert sum(r['module']=='02-carriers'for r in a)==68
assert len(data('link44'))==27
def same(x,y,tol=.000001):
    assert abs(float(x)-float(y))<tol,(x,y)
for r in data('load44'):
    v=r['reference']
    movers=a if v=='S44_with_02'else [s for s in a if s['module']!='02-carriers']
    movers=movers+(g if int(r['growth'])else [])
    ext=r['pose']=='extended_half'
    toy=0 if r['pose']=='parked_empty'else .5
    arm=(722.4 if ext else -12.6,-265,930)
    base=60 if v=='Hermes_arithmetic'else 0
    key=r['scenario']+'_g'
    total=sum(float(s[key]) for s in movers)/1000+toy+base
    same(total,r['kg'])
    for i,axis in enumerate('xyz'):
        k=('ext_' if ext else '')+axis
        moment=sum(float(s[key])*float(s[k])for s in movers)/1000+toy*arm[i]+base*(103 if i==2 else 0)
        same(moment/total,r[axis+'_mm'])
    same((float(r['z_mm'])-300)*total/1000,r['about300_kgm'])
    if base:same(110-total,r['available_kg'])
for r in data('energy44'):
    same(float(r['dispatch_Wh'])-float(r['EE44_load_Wh']),r['energy_margin_Wh'])
data_rows=data('pack44')
assert len(data_rows)==120 and len(data('load44'))==54 and len(data('energy44'))==280
for r in data_rows:
    same((float(r['pack_z'])-float(r['max_z_if_others_fixed']))*(float(r['payload_kg']) -
        next(float(z['payload_kg'])-12.5 for z in data_rows if z['scenario']==r['scenario'] and z['growth']==r['growth'] and z['extended']==r['extended'] and z['pack']=='B60'))/1000,r['about300_kgm'])
print('Verified',len(a)-1,'solids and one L21 lead allowance, 54 moment records, 120 pack sensitivities, 280 energy records.')

