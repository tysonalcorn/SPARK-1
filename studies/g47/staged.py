# SPDX-License-Identifier: MIT
"""Service order and assembly-level overlays. No power or handling release."""
from transfer import *
def test():
    v,w=jig()
    caps={k:v.pop(k) for k in list(v)if k.startswith('cap')}
    b=read_gauge('lower')|read_gauge('draw_lugs')
    rows=[];stages=[]
    for p,sg in [('D',1),('U',-1)]:
        local={k:flip(t,sg)for k,t in b.items() if max(sg*dims(t)[i]for i in (1,4))>=160}
        def test(k,parts,rest,deltas):
            for dy in deltas:
                pair=[]
                compare(p+k+str(dy),{m:s.translate((0,dy,0))for m,s in parts.items()},rest,pair)
                stages.append(dict(side=p,group=k,dy=dy,count=len(parts),neighbors=len(rest),near=len(pair),hits=sum(r['hit']for r in pair)))
                rows.extend(pair)
        def select(pred):return {k:local.pop(k)for k in list(local)if pred(k)}
        if p=='D':
            sc=select(lambda k:k.startswith('AMrisers')and '_M4_'in k)
            test('top screws',sc,local,[0,4,14,27])
            test('top',select(lambda k:k.startswith('Dtop_')),local,[0,1,16,50,125,200])
        test('lid screws',select(lambda k:k.startswith(p+'lid_M4_')),local,[0,5,15,25])
        for part in ['fore','aft']:
            test(part,select(lambda k:k==p+part+'_cover'),local,[0,1,5,12,27,55,100,178,220])
        test('bridge screws',select(lambda k:k.startswith(p+'beam_screw')),local,[0,8,19,60])
        test('bridge',select(lambda k:k==p+'face_bar'),local,[0,8,32,102])
        test('receiver',v|w,local,[250,100,36,12,1,0])
        local.update(v|w)
        test('gate screws',select(lambda k:k.startswith(p+'gateM5_')),local,[0,5,17,40])
        test('gate',select(lambda k:k.startswith(p+'0lock')),local,[0,5,15,58,130])
        test('keepers',caps,local,[245,120,33,1,0])
        local.update(caps)
        cart=select(lambda k:payload(k,p) or k in w)
        test('travel',cart,local,[0,10,50,85,100,150,177,205,240])
        if p=='D':export('extended',v|caps|{k:t.translate((0,240,0))for k,t in cart.items()})
    save('staged_hits',rows);save('staged',stages)
if __name__=='__main__':test()
