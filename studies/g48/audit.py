# SPDX-License-Identifier: MIT
"""Check exported STEP solids, placement inventory and failure witnesses."""
from core import *
rows=[]
for name in ['hardware','covers','deep','locator','receiver','keeper','pilot']:
    expected=data(name)
    s=cq.importers.importStep(str(out/(name+'.step'))).val().Solids()
    error=abs(sum(b.Volume() for b in s)-sum(float(r['mm3']) for r in expected))
    print(name,len(s),len(expected),error,flush=True)
    assert len(s)==len(expected) and error<1.0 and all(b.isValid() for b in s)
    rows.append(dict(component=name,step_solids=len(s),vol_error_mm3=error))
ret={**bounds('remain'),**bounds('installed'),**bounds('keeper')}
v=bounds('vehicle')
assert set(ret)==set(v) and len(v)==2138
assert all(max(abs(x-y) for x,y in zip(v[i],ret[i]))<=.0005 for i in v)
for name in ['metal_fit','cover_fit','keeper_fit','deep_fit','index_fit','checks','pilot_fit']:
    assert all(int(r['hit'])==0 for r in data(name)),name
hits=[r for r in data('keeper_whole') if int(r['hit'])]
assert len(hits)==4 and all(r['label']=='after' and r['other']=='D24_exclusion' for r in hits)
assert len(data('service'))==140 and len(data('transfer'))==96
assert sum(int(r['all_constraints']) for r in data('stack'))==72
assert all(float(r['old_head'])==0 and float(r['bridge'])>70 for r in data('witness') if float(r['pull'])==.05 and not float(r['offset']))
assert sha256((home/'input'/'S47-narrow.zip').read_bytes()).hexdigest()=='98eaa3168f8279a20d068a747f8696c7256e8a1817c3ca65cd68586d25fd1476'
save('qa',rows)

