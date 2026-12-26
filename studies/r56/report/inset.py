"""R56 CAD bounds. These are detached shape placement studies only."""
from service import *
r=Path(sys.argv[1])/'studies/r54/native'
ref=rows(r/'order.csv')
def fetch(k):
 t=next(x for x in ref if x['id']==k)
 return cq.Shape.importBrep(str(r/t['file'])).Solids()[int(t['solid_index'])]
v=read(g/'support.brep',ids(g/'support.csv'))
w=v['F52_TR622102']
assert abs(w.Center().x-182)<.01
for part in ['D14_R_fascia','D14_L_fascia']:
 t=fetch(part)
 for x in [182,194,196,198,200,203,205.256,212.935]:
  gauge=w.translate((x-182,0,0))
  print('contact X, fascia, gap mm and overlap cubic mm',x,part,round(gauge.distance(t),6),round(conflict(gauge,t),6))
for f in ['R52','F52']:
 n=v[f+'_pin'];t=v[f+'_TR622102']
 print(f,'sensitivity shifted hub gap to pin and spacers')
 for dx in [0,.02,.1]:
  moved=t.translate((0,dx,0))
  print('axial',dx,'mm',*[round(conflict(moved,v[f+'_'+k]),5)for k in ['spacer0','spacer1']])
# Rear release margin in a free volume with no fixture installed. Do not infer tool access from this.
left=fetch('Rwall')
p=v['R52_pin'].translate((0,-62,0));gate=v['R52_fork']
print('after 62 bare rear clearance to fork and wall mm',round(p.distance(gate),5),round(p.distance(left),5))
for c in [2,5,10,14,20]:
 q=cq.Solid.makeBox(22+c*2,60.7+c*2,204.5,(-240-c,-98.5-c,-140))
 print('isotropic carried envelope excess, rear fork, wall',c,*[round(conflict(q,k),3)for k in [gate,left]])
