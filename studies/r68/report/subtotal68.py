# SPDX-License-Identifier: MIT
"""Reconcile selected article, drive kit, joint, and replacement head lots."""
import csv,sys
from decimal import Decimal as D
from pathlib import Path
from collections import Counter
S,G,L=map(Path,sys.argv[1:])
def read(d,n):
    with (d/(n+'.csv')).open() as f:return list(csv.DictReader(f))
def num(r,k):return D(r[k])
def close(a,b,eps='.00001'):assert abs(D(str(a))-D(str(b)))<D(eps),(a,b)
def px(x):return round(x,2)
def usd(a,k):return sum(num(r,k) for r in a if r['currency']=='USD' and r[k] not in ('TBD','open'))
def one(a,**kw):
    row,=[r for r in a if all(r[k]==v for k,v in kw.items())]
    return row
orig=read(S,'allocation')
assert len({r['id']for r in orig})==len(orig)
article=[r for r in orig if r['pool']=='article']
print('S63-P priced, open, other pools (all rows)',sum(r['low']!='TBD'for r in article),sum(r['low']=='TBD'for r in article),Counter(r['pool']for r in orig if r['pool']!='article'))
q=read(S,'scope')
bodies=read(S,'Pindex')
assert Counter(n for r in q for n in r['ids'].split())==Counter(r['id'] for r in bodies)
assert all(len(r['ids'].split())==int(r['bodies']) for r in q)
def names(ref):
    return [n for r in q if r['owner']==ref for n in r['ids'].split()]
assert set(names('S18'))=={'D58_pack','U_foam'} and len(names('S1'))==8
assert len(names('P1'))==16 and len(names('P3'))==8
assert all(float(one(article,id=k)['qty_or_lot'])==v for k,v in [('S1',4),('P1',16),('P3',8),('S18',2)])
print(len(bodies),'instances indexed, assigned to S66 open pool',len(names('S66')))
# A part ID alone cannot demonstrate a second C1 station.
matches=[]
for r in bodies:
    t=[float(r[a.upper()])-float(r[a]) for a in 'xyz']
    if max(abs(i-j) for i,j in zip(t,[55.6,55.6,41.3]))<.1:matches.append(r['id'])
print('C1 envelope matches',matches,'budgeted',one(article,id='E-SENS-02')['qty_or_lot'])
gc=read(G,'coordinated')
neck=read(L,'BOM45')
assert len(set(r['lot'] for r in neck))==len(neck)
b=read(G,'corner_cost')
for side,mode in [('low','lean'),('high','planning')]:
    roll=one(read(S,'replace'),side=side)
    s_total=usd(article,side)
    close(s_total,roll['P_L42_USD'])
    assert sum(num(r,side)for r in article if r['currency']=='CNY')==9116
    assert sum(num(r,side)for r in article if r['currency']=='EUR')==D('3.70')
    base=usd([r for r in article if r['lot']!='head'],side)
    assert s_total-base==D('3913.71')
    scorner=usd([r for r in article if r['lot']=='corner'],side)
    old=usd(b,'four_'+side)
    first=usd(b,'first_'+side)
    delta=num(one(article,id='P1'),side)-num(one(b,id='6538'),'four_'+side)
    blank=num(one(article,id='P2'),side)
    labor=num(one(article,id='P4'),side)
    close(scorner,old+delta+blank+labor)
    close(scorner,roll['P4_USD'])
    close(first+delta/4+blank+labor/2,roll['first_P_USD'])
    assert usd([r for r in article if r['lot']=='payload'],side)==usd([r for r in gc if r['group']=='payload'],side)+130
    assert usd([r for r in article if r['lot']=='power'],side)==usd([r for r in gc if r['group']=='power'],side)
    close(usd(gc,side)+130+scorner-old,roll['P_L44_USD'])
    paid=usd([r for r in article if r['kind']=='shop'and r['lot']!='head'],side)
    print(side,'one P USD + CNY2279 / four P USD + CNY9116',roll['first_P_USD'],scorner,'non-head subtotal',base,'of which shop USD',paid,'hours at 90',px(paid/90))
    for option,groups in [('parked',['support','rails','stationary','head','audio']),('moving',['support','rails','yaw','head','audio'])]:
        cost=one(read(L,'cost45'),option=option,case=mode)
        parts=[r for r in neck if r['group']in groups]
        work=[r for r in read(L,'shop45') if r['mode']==mode and r['group'] in groups]
        close(usd(parts,'extended'),cost['reference'])
        assert sum(r['extended']=='TBD'for r in parts)==int(cost['unknown'])
        inc=sum(num(r,'allowance') for r in work)
        hrs=sum(num(r,'hours') for r in work)
        close(inc,cost['material'])
        close(hrs,cost['paid_h'])
        close(sum(num(r,'hours')*num(r,'rate')for r in work),cost['paid'])
        net=usd(parts,'extended')+inc
        close(net+num(cost,'paid')+num(cost,'tax')+num(cost,'freight'),cost['partial_assembled'],'.005')
        if option=='moving':
            ref=one(read(L,'budget45'),case=mode)
            close(net+90*hrs,ref['L45']);close(base+net+90*hrs,ref['partial_USD'])
        print(side,option,'L45 USD, 90/h ex head freight & tax',px(base+net+90*hrs),'with head-specific scenario instead',px(base+num(cost,'partial_assembled')),'open head rows',cost['unknown'])
print('Each USD article needs CNY 9116 once. EUR 3.70 applies to L42 only. No fixture, commissioning, full landed total or purchase approval.')

