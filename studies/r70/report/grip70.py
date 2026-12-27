# SPDX-License-Identifier: MIT
"""Independent friction bracket with no drive or brake torque ceiling."""
from lip70 import shape,check,mass,rows,itertools
for mode,loss in [('travel',0),('hold',1),('balance',1),('drag',1)]:
    def fits(mu):
        for d,h in itertools.product((-1,1),(-6.35,6.35)):
            task=('up' if h>0 else 'down') if mode=='travel' else mode
            for spot in shape(d,0,'narrow',h):
                for grade,j in itertools.product([-.02,0,.02],range(4) if loss else [-1]):
                    if not check(spot,d,task,j,False,(mu,mu),grade,mass,None):return False
        return True
    old,=[r for r in rows('grip') if r['mode']==mode and int(r['one_out'])==loss and r['variable']=='even' and r['h']=='6.35']
    lo,hi=0,1.5
    if not fits(hi):
        assert int(old['over_1p5'])
        print(mode,'fails even at 1.5, torque uncapped')
        continue
    for i in range(17):
        mid=(lo+hi)/2
        if fits(mid):hi=mid
        else:lo=mid
    assert abs(float(old['minimum_at_most'])-hi)<.0003,(mode,lo,hi)
    print(mode,'uniform friction %.6f to %.6f, torque uncapped'%(lo,hi))

