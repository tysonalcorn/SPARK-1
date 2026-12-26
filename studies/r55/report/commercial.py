"""Compare the S50-B envelope and retained key external parts to the R54 public reference."""
from mount import *
from itertools import product
from math import fsum,hypot
R=Path(sys.argv[1])/'studies/r54'
Q=Path('../S50/studies/s50')
a=rows(R/'S49F/studies/s49/out/ledger.csv')
drop=rows(Q/'base/displacements.csv')
gone={r['id'] for r in drop}
assert len(drop)==len(gone)==225
b=[r for r in a if r['id']not in gone]
assert len(b)==2019
m=fsum(float(r['kg']) for r in b)
print('S49F less displaced rows, retained count, kg, shortfall kg and percent of rating',len(b),round(m,6),round(m-60,6),round((m-60)/.6,5))
print('retained CG',*[round(fsum(float(r[k])*float(r['kg']) for r in b)/m,4)for k in 'xyz'])
native=rows(R/'native/order.csv')
panels={r['id'] for r in native if r['group'].startswith('panels')}
removed={r['native_id']for r in rows(R/'derived/drive/delta.csv')}|set(ids(Q/'out/retired.csv'))|{'D24_exclusion','S25_dummy'}
print('S50-A untouched panels by derivation',len(panels-removed),'exceptions',sorted(panels&removed))
retire={t['id']for t in rows(Q/'out/E52-overlay.csv')if t['action']=='retire'}
print('EE52 fixed panel changes',sorted(retire&panels))
p=next(k for k in native if k['id']=='C30_crossmember')
assert p['id']not in gone
q=cq.Shape.importBrep(str(R/'native'/p['file'])).Solids()[int(p['solid_index'])]
v=common(q,cq.Solid.makeBox(4,4,4,(58,-2,198)))
assert abs(v-64)<1e-6
# The norm is convex. All allowable XY placements are convex combinations of the four corners.
h=max(hypot(x-X,y-Y)for x,y,X,Y in product((58,62),(-2,2),(-57,123),(-121.7,58)))
print('crossmember common cubic mm, reservation margin at worst placement mm',round(v,6),round(225-h,6))
assert h<225 and m>60
