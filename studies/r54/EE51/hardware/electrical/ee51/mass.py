"""Signed replacements relative to the supplement. All CGs remain analytical estimates."""
from base import *
from itertools import product
def table(k):return read(O/(k+'.csv'))
def gram(r):
 k=r['id']
 if k in ('D_back','D_fork','U_gate','U_back','D_guard','U_guard'):return float(r['volume'])*1.4e-6
 if k.startswith(('foot','U_foot','D_mount','U_mount','D_lock','U_lock')):return float(r['volume'])*7.85e-6
 return 0.
def coord(r):
 b=[float(x)for x in r['bounds'].split()];return [(b[i]+b[i+3])/2 for i in range(3)]
ob=next(r for r in rows('overlay_mass')if r['power']=='unallocated'and r['rib']=='0'and r['unit']=='5')
bc={r['id']:r for r in rows('Sledger')}
mass=[];entries=[]
cost=read(P/'delta.csv')
for arch in ['shared','split']:
 both=arch=='split'
 def add(tag,m,p):
    entries.append(dict(option=arch,part=tag,kg=m,x=p[0],y=p[1],z=p[2]))
 def rail(k,m):
    add(k,m,coord(next(r for r in table('bay_'+arch)if r['id']==k)))
 add('exact G49 supplement unallocated with 4 x 5 kg and object',float(ob['kg']),[float(ob[k])for k in 'xyz'])
 for tabletag,ds,sign in [('old',rows('interface'),-1),('new',table('installed'),1)]:
    for r in ds:
        if gram(r):add(tabletag+' '+r['id'],gram(r)*sign,coord(r))
 for part in ['D_AM','D_DC24']:
    r=bc[part];add('retire '+part,-float(r['kg']),[float(r[k])for k in 'xyz'])
 rail('Uarm',1.19);rail('Uyaw',.287);rail('Daux',.287)
 if not both:
    rail('D26',1.45);rail('protect0',.112);rail('protect1',.112)
 else:
    rail('D26A',.287);rail('D26B',.287)
    add('unplaced second isolated aux sensitivity',.287,[0,0,410])
    add('unplaced separated electronic banks sensitivity',4*.065,[0,0,410])
 # Keep S48 harness, old connector weights, D fuses and upper contactors in both. No budget deletion for lighter devices.
 active=[v for v in entries if v['option']==arch]
 partial=sum(float(r['extension']) for r in cost if r['id']in (['A-ARM','U48','B-TEP','B-ESX']if both else['A-ARM','U48','A-AUX','A-DRIVE','A-CA']))
 for unit,overhead in product([4,5,5.5,6.2],[0,.6,1.2]):
    dm=4*(unit-5)
    # Module midpoint inferred from the exact 4 kg and 5 kg G49 ledgers.
    ref=next(r for r in rows('overlay_mass')if r['power']=='unallocated'and r['rib']=='0'and r['unit']=='4')
    cp=[(float(ob['kg'])*float(ob[k])-float(ref['kg'])*float(ref[k]))/4 for k in 'xyz']
    kg=sum(t['kg']for t in active)+dm+overhead
    xyz=[(sum(t['kg']*t[k]for t in active)+dm*cp[j]+overhead*q)/kg for j,(q,k)in enumerate(zip([0,0,400],'xyz'))]
    mass.append(dict(option=arch,unit=unit,extra_kg=overhead,kg=kg,X=xyz[0],Y=xyz[1],Z=xyz[2],delta110=110-kg,maxunit=unit+(110-kg)/4,
        subtotal_reg_USD=partial,with_B30_pair_USD=1299.98+partial))
write('mass',mass);write('changes',entries)
kits=[]
for k in [1,2,3]:
 kits.append(dict(sets=k,installed=2,spares=2*(k-1),bare_installed=12,spares_kg=12*(k-1),bundle_chargers=2*k,scheduled_chargers=2,USD=1299.98*k,guards_offboard_kg=sum(gram(r)for r in table('protected'))))
write('kits',kits)
print(mass[3],mass[15])
