"""Reconcile units, ownership and limits. Invoke from studies/r59, or pass separate S54 out directory while staging."""
from pathlib import Path
import csv,sys,math
from decimal import Decimal as D
s=Path(sys.argv[1])if len(sys.argv)>1 else Path('S54/studies/s54/out')
g=Path('G56/studies/g56/results')
e=Path('EE56/hardware/electrical/ee56/tables')
f=Path('EE57/hardware/electrical/ee57/tables')
def read(p,stem):
    return list(csv.DictReader((p/(stem+'.csv')).open()))
def one(rows,**a):
    r,=[row for row in rows if all(row[i]==str(j)for i,j in a.items())]
    return r
def kg(rows,**a):return float(one(rows,**a)['kg'])
def check(x,y):assert abs(x-y)<.000001,(x,y)
def sums(rows):return sum(float(r['kg'])for r in rows)
pose=read(Path(__file__).parent,'pose59')
src=kg(pose,source='S53')
d=read(s,'delta')
control=sums([r for r in d if r['group']=='EE56'])
ball=sums([r for r in d if r['group']=='bearings'])
check(control,-.367);check(ball,.0082)
print('Signed kg changes from S53',format(src,'.8f'))
for group in sorted({r['group']for r in d}):
    print(' S54',group,round(sums([r for r in d if r['group']==group]),8))
gchange=sums(read(g,'delta'))
print(' G56 same EE56 controller allocation plus mechanical change',round(gchange,8))
e0=read(e,'sizing')
headcost=kg(e0,case='s',pose='park_test',head='L32',aux='TEQ')-kg(e0,case='s',pose='park_test',head='F',aux='TEQ')
check(src+control,kg(e0,case='s',pose='park_test',head='L32',aux='TEQ'))
L=read(Path('L34'),'mass34')
M=read(f,'mass')
for version,q in [('S54',src+sums(d)),('G56',src+control+gchange)]:
    check(q,kg(pose,source=version))
    if version=='S54':check(q,kg(read(s,'mass'),pose='park_test',kg_per_drive=5))
    else:check(q,kg(read(g,'lift_vehicle'),pose='park_test',head='L32'))
    print(version,'park_test L32 kg %.6f'%q)
    for head in ['F','F34','R34B']:
        h=kg(L,variant=head,category='with ring' if head=='R34B' else 'named')
        val=q-headcost-kg(L,variant='F',category='named')+h
        for reverse in [0,.367]:
            j=one(M,scene=version,head=head,reverse_credit=reverse)
            check(h,float(j['head_kg']));check(val+reverse,float(j['kg']))
            check(5+(110-val-reverse-2)/4,float(j['per_drive_plus2']))
        print(' ',head,'kg %.6f, no 367g credit %.6f, last with +2 kg inside 110 allows %.6f kg/station'%(val,val+.367,5+(110-val-.367-2)/4))
# Electronic purchase lots. Hardware removed with superseded mounting is retired once.
bom=read(s,'lots'); control=read(e,'BOM56')
assert all(len(set(r['id']for r in b))==len(b)for b in (bom,control))
diff=[]; known=0; totals=[D('0'),D('0'),D('0')]
for a in bom:
    epart=a['id'].startswith('E-')
    if epart:
        known+=1
        i=a['id'][2:];b=one(control,id=i)
        if a['quantity']!=b['count']+' '+b['unit']:diff.append((i,b['count'],a['quantity']))
        assert a['USD_group']==b['extUSD']
        if a['USD_group']!='TBD':
            assert D(b['count'])*D(b['USD'])==D(b['extUSD'])
            totals[0]+=D(b['extUSD'])
    for j,k in [(1,'USD_group'),(2,'GBP_group')]:
        if a[k]!='TBD':totals[j]+=D(a[k])
assert diff==[('TBOLT','8','4 ea')]
assert totals==[D('2613.73'),D('2691.53'),D('2.28')]
print(len(bom),'study groups,',known,'EE56 matches, quantity changes',diff)
print('Nested EE56 USD, S54 USD, S54 GBP, all partial, no procurement:', *totals)
for n in ['E-WH-S','E-FMNT','E-CHOLDER','skin-reinstate','E-AX']:
    r=one(bom,id=n)
    print(n,r['quantity'],r['mapped'],'linked occurrences')
access=read(s,'access')
for p in ['controller','fork','loaded','rail','restore56.3','restore57.0','TEQtool']:
    a=[i for i in access if i['phase']==p]
    print(p,len(a),'gauges with conflicts early/late/skin off:',*[sum(float(i[k])>0 for i in a)for k in ['early','late','skin_off']])
for name in ['poses','s54_poses']:
    a=read(f,name);slide=[i for i in a if i['case']=='slide'];tilt=[i for i in a if i['case'].startswith('nose')]
    assert len(slide)==96 and not any(int(i['intersections'])for i in slide)
    assert len(tilt)==16 and sum(int(i['intersections'])!=0 for i in tilt)==11
    print(name,'96 clear slides, 11/16 tilted bind')
# Independent journal sizing arithmetic and count comparisons.
w=one(read(g,'bearing_summary'),axis=-45,part='6004')
p=float(w['radial']);out=p+250*47/45
check(4980/(1.5*out),float(w['with_thrust']))
print('6004 conditional radial bound with thrust moment %.2f N, ratio %.4f'%(out,4980/(1.5*out)))
theta=out*45**2/(3*200000*math.pi*20**4/64)
print('47 mm thrust arm, simple 20 mm shaft chord, estimated inboard slope %.4f arcmin'% (theta*10800/math.pi))
print('2 arcmin illustrative budget would leave %.2f um across 45mm before bore and bearing tolerances'%((math.pi/5400-theta)*45000))
for x in [0,2]:
    r=one(read(g,'floor_witness'),fault='both_arm',stroke=x,group='cart')
    print('G56raised both arm treads lost, stroke',x,'mm. Face hits',r['hits'],'of',r['n'],'witness',r['witness'],r['length_mm'],'mm')
for fault in ['service','A','B','RF_open','jam_RF','arm_side']:
    t=one(read(g,'lift_brake_summary'),grade=.02,muL=.6,muR=.2,fault=fault,g_target=.05)
    print('G56raised split grip at 2%, 0.05g',fault,t['meets'],'of',t['count'],'margin N',t['margin'])
print('No rating, purchase, build, operation or release.')

