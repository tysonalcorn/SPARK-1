# SPDX-License-Identifier: MIT
"""Independent L49 component scope and pickup check. Stationary comparison only."""
import csv, math, sys
from pathlib import Path
root=Path(sys.argv[1])
def rows(name):
 with (root/(name+'49.csv')).open()as f:return list(csv.DictReader(f))
def check(a,b):assert math.isclose(float(a),float(b),abs_tol=1e-7)
d=sum(float(i['kg'])for i in rows('delta'))
for line in rows('mass'):
 check(float(line['L48'])+d+float(line['open_allowance']),line['head'])
print(f"Head excluding bench kit and open items {float(rows('mass')[0]['head']):.6f} kg. Change {d:+.6f} kg")
b=[r for r in rows('BOM')if r['group']in 'support rails yaw head audio'.split()]
assert len(b)==138 and len(set(p['lot']for p in b))==138
missing=sum(p['currency']=='TBD'for p in b)
u,e=[sum(float(p['extended'])for p in b if p['currency']==k)for k in ('USD','EUR')]
for p in b:
 if p['currency']!='TBD':check(float(p['orders'])*float(p['unit_or_pack']),p['extended'])
bounds=[]
for p in rows('cost'):
 if p['group']=='installed'and p['rev']=='49':
  check(missing,p['unknown']);check(u,p['knownUSD']);check(e,p['knownEUR'])
  bounds.append(u+float(p['allowance'])+float(p['labor']))
print(f'Known USD {u:.2f}, EUR {e:.2f} and {missing} unresolved. Allowance and shop comparison USD {min(bounds):.2f} to {max(bounds):.2f} plus EUR.')
seq=[]; direct=[]; ok=0
for p in rows('power'):
 t,a,v,h,m,i,eff=(float(p[k])for k in ('temp','tol','V','hold','mon','amp','eta'))
 k=a*(1+.00393*(t-20))
 r=52.84*k
 base=10.1+(.72/k+m+1.5*i)/eff
 pickup=base+v**2/(r*eff)
 peak=base+max(3,h**2/(r*eff))
 energy=.044*.8*eff*29.5*5
 within=(peak<=25 and energy>v**2*.15/r and h>=12)
 ok+=within
 check(peak,p['peak']);check(pickup,p['direct']);check(within,p['within'])
 if (t,a,v,h,m,i,eff)==(20,1,24,12.6,6.16,.07,.85):nom=(peak,pickup,base+(.7*.45)**2*r/eff)
 seq.append(peak);direct.append(pickup)
assert ok==414 and len(seq)==576
print('Nominal sequenced %.3f W, direct %.3f W, timing-test current %.3f W'%nom)
print(f'Sequenced peak {max(seq):.3f} W, direct peak {max(direct):.3f} W. {ok}/{len(seq)} inside modeled gates.')

