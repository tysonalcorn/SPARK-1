"""Map every proposed piece and nominally straight tool to one register row."""
from shared import *
import re
inventory=[]
parts=read(D/'add.csv')
for r in read(Path(__file__).parent/'catalog.csv'):
    group=[t for t in parts if re.fullmatch(r['id_full_match'],t['id'])]
    assert group
    inventory.append(dict(catalog=r['catalog'],installed_qty=len(group),
                          modeled_kg=round(sum(float(t['kg']) for t in group),6),
                          historic_pack_USD=r['historical_USD'] or 'OPEN',ids=' '.join(t['id'] for t in group)))
assert sum(r['installed_qty'] for r in inventory)==84
out('stock',inventory)
tools=read(D/'tools.csv')
paths=[]
for s in (1,-1):
    names=['main'+str(i)+'_'+k for i in range(4) for k in ('driver','socket')]
    names+=['caster'+str(i)+str(j)+'_'+k for i in range(2) for j in range(2) for k in ('head','socket')]
    names+=['wheel_'+str(x)+'_'+str(z) for x in (-45,29) for z in (48,93)]
    for name in names:
        test=side(s,name)
        obstruct=[r['part'] for r in tools if r['test']==test and r['intrudes']=='YES']
        paths.append(dict(test=test,study_obstruction='YES' if any(x.startswith('D31_') for x in obstruct) else 'no',
                          registered_obstructions=len(obstruct),parts=' '.join(obstruct),status='HOLD'))
assert {r['test'] for r in tools} <= {r['test'] for r in paths}
out('access',paths)
print(len(paths),'tool axes,',len(inventory),'stock groups')
