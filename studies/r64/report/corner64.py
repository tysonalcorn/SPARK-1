# SPDX-License-Identifier: MIT
"""Costs by station before vehicle conversion, independent catalog section fit.
Usage: python3 -B report/corner64.py G61/studies/g61/results EE63/.../tables"""
import csv, sys
from collections import Counter
from pathlib import Path
from decimal import Decimal as D
from math import pi
g,e=map(Path,sys.argv[1:])
def load(p,n):
    with (p/(n+'.csv')).open(encoding='utf-8-sig')as f:return list(csv.DictReader(f))
def by(rs,key='line'):
    r={s[key]:s for s in rs};assert len(rs)==len(r)
    return r
def local(n):return load(Path(__file__).parent,n)
def eq(a,b):assert abs(float(a)-float(b))<.00001,(a,b)
def us(v):return format(v,'.2f')
C=by(load(g,'corner_cost'))
B=by(load(g,'BOM_delta'))
X=by(load(g,'corner_totals'),'case')
q=by(load(g,'corner'),'id')
M=load(g,'map')
seen=Counter(r['bucket'] for r in M)
for i,r in B.items():
    assert int(r['grouped_occurrences'])==seen[i]
    if r['extended']!='TBD':eq(D(r['unit_price'])*D(r['stock_count']),r['extended'])
for i,r in C.items():
    if r['price']!='TBD':
        eq(D(r['per_corner'])*D(r['price'])/D(r['shared_yield']),r['allocated'])
budget={i:D(v['allocated']) for i,v in C.items()if v['allocated']!='TBD'}
def sub(keys):return sum(budget[i] for i in keys.split())
a={i:D(r['extended'])for i,r in B.items()if r['scope']=='active' and r['extended']!='TBD'}
native=sum(t for k,t in a.items() if B[k]['currency']=='USD')
euro=sum(t for k,t in a.items() if B[k]['currency']=='EUR')
print('G61 bill, occurrences',len(B),len(M),'USD',us(native),'EUR',us(euro))
for k in ('M','D','H','S','B','W'):eq(a[k],budget[k]*4)
for tag in ('LF','LB','RF','RB'):
    view=[r for r in M if r['id'].startswith((tag+'_','pad_'+tag+'_'))]
    needed=dict(M=1,B=2,H=1,W=1,S=1,MU=4,VS6=4,A6=4,K8=1,E8=1,E2=1,MR=1,RR=1)
    assert Counter(r['bucket'] for r in view)==needed
assert len(q)==sum(needed.values())
print('Corner bodies',len(q),'each x4. Whole shared lines after subtracting corner quantities',
      {k:seen[k]-4*needed[k]for k in ('VS6','A6','MU')})
core=sum(budget[i] for i in budget if C[i]['kind']=='reference' and C[i]['currency']=='USD')
analog=sum(budget[i] for i in budget if C[i]['kind']=='analog')
stand=core+3*sub('H S')
for name,t in [('core parts allocated',core),('core stand-alone stock',stand),('analog allowances',analog)]:
    eq(X[name]['low'],t);eq(X[name]['four_low'],4*t)
# Positive retirement of the matching whole-stock lines. K5 optional spare excluded.
print('USD allocated core / initial cash / four shared / repeated stand-alone excess',
      core,us(stand),us(4*core),us(4*(stand-core)))
print('Out-of-core placeholders including unfit static brake',analog,'open work',sum(r['kind']=='required'for r in C.values()))
print('Core add to whole USD if chosen once',us(4*(core-sub('M D B H S'))))
print('Single EUR wheel / four',sub('W'),us(4*sub('W')))
# Standard internal DHO-52 groove width + edge per manufacturer. No strength credit.
def ext(k):return tuple(map(float,q['RF_'+k]['bounds'].split()))
def span(k):
    r=ext(k)
    return -r[4],-r[1]
h0,h1=span('housing')
inner,outer=span('bearing0'),span('bearing1')
for t in (inner,outer):eq(t[1]-t[0],15)
gaps=(inner[0]-h0,h1-outer[1])
need=2.15+4.50
print('Bearing lands inward/outward mm',gaps,'groove+edge',need,'short by',tuple(round(need-x,3)for x in gaps))
print('Wheel start beyond housing',span('tire')[0]-h1,'motor pilot assumed gap to spindle face',span('stub')[0]-156.5)
# Height check relative to opposite bore edge per 459719, positive means room.
ceiling=(ext('tire')[2]+ext('tire')[5])/2-25/2+28.3
eq(ext('key')[5],90.5);eq(span('key')[1]-span('key')[0],45)
print('Wheel key room mm (corrected, previous)',round(ceiling-ext('key')[5],3),round(ceiling-91.5,3))
for T in (25,50):
    F=T*2000/25
    print('Key only Nm, N, ideal land length, mean MPa shear, flank',T,round(F),37,round(F/(37*8),3),round(F/(37*3),3))
assert span('keeper')[0]-span('stub')[1]==1
print('Hub stands proud mm',span('keeper')[0]-span('stub')[1],'M8 nominal engagement before runout',span('stub')[1]-span('retainer')[0])
# Shop modeling. Include no rejected brake prices. Independent residual scope excludes existing labor.
W=load(g,'workshop')
hrs=[]
for level in ('low','high'):
    for r in W:eq(D(r[level+'_hours'])*D(r['rate']),r[level])
    h=sum(D(r[level+'_hours'])for r in W)
    hrs.append(h)
    eq(X['core with four analogs and workshop allowance'][level],core+analog+h*90)
print('G61 h and scoped cost with analogs per allocated corner',hrs[0],hrs[1],core+analog+hrs[0]*90,core+analog+hrs[1]*90)
assume=local('residual64')
for mode,h,rate in [('low',hrs[0],70),('planning',sum(hrs)/2,90),('high',hrs[1],120)]:
    # Scenario rates are assumptions, not supplier prices. All per station except one shared fixture.
    each=sum(D(r[mode]) for r in assume if r['charge']=='each')
    fixed=sum(D(r[mode]) for r in assume if r['charge']=='once')
    subtotal=core+sub('A6 MR MK')+each+h*rate
    print(mode,'USD per local allowance, shop, project setup, single cash, four cash, repeat average',
          *(us(t)for t in (each,h*rate,fixed,subtotal+stand-core+fixed,4*subtotal+fixed,subtotal+fixed/4)))
print('Rates and unresolved allowances are not quotes. Add EUR wheel separately. PC supply separate below.')
parts=load(e,'parts');prices=load(e,'cost');bridge=load(e,'bridge')
totals={}
for r in parts:
    if r['subtotal']!='TBD':eq(D(r['price'])*D(r['units']),r['subtotal'])
for key,tags in [('HG G61 partial','whole_G61'),('RS direct','both RS direct'),('HG one','both HG one'),('HG split','both HG split'),('HG central','both HG central')]:
    selected=[i for i in parts if i['segment'] in tags.split()and i['currency']=='USD' and i['subtotal']!='TBD']
    value=sum(D(i['subtotal'])for i in selected)
    eq(next(r['reference_sum']for r in prices if r['path']==key and r['ccy']=='USD'),value)
    totals[key]=value
print('EE63 USD matched categories: RS vs HG savings, one / split / central',*[us(totals['RS direct']-totals['HG '+k])for k in ['one','split','central']])
net=sum(D(r['subtotal'])for r in bridge if r['currency']=='USD'and r['add']=='1'and r['subtotal'] not in ('TBD','covered'))
eq(net,totals['HG split']+native-sub('M D B')*4-a['BP']-D('97.89'))
print('EE63 bridge G61 plus split reference excluding overlapped pack and rail',us(net),'USD, with incremental core',us(net+(core-sub('M D B H S'))*4))
cf=next(D(r['price'])for r in parts if r['code']=='CF_split')
hs=next(D(r['price'])for r in parts if r['code']=='HS_split')
cl=next(D(r['price'])for r in parts if r['code']=='CL_split')
print('Two separately controlled HG groups shared conversion + output clamp references only',us(2*(cf+hs+cl)))
print('Scope arithmetic only. No transfer of fit, strength, torque, braking or purchasing authority.')
ins=load(e,'inset_BOM')
t=sum(D(r['partial'])for r in ins if r['currency']=='USD' and r['count']=='1' and r['partial'] not in ('TBD','retired'))
eq(net-D('297.27')+D('97.89'),t)
print('Rail swap, partial USD, unique reference delta vs bridge, other unpriced rows',us(t),us(t-net),sum(r['partial']=='TBD'for r in ins))
print('Shared 4 local planning plus split conversion subset only USD',us(4*(core+sub('A6 MR MK')+661+sum(hrs)/2*90)+240+2*(cf+hs+cl)))
print('12 inch bars one article and 18 inch pair batch USD core',us(core-sub('H S')+176+D('43.45')),us(4*core-D('65.17')+D('55.86')))

