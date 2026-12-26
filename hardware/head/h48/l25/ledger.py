"""Reconcile S46 G46 and EE47 A. yaws are sensitivity assumptions only. No power release."""
from capture import *
from collections import defaultdict
def read(path):return list(csv.DictReader(open(path+'.csv')))
def vec(k,x,y,z):
 t=float(k);return np.array((t,t*float(x),t*float(y),t*float(z)))
def part(r,f='kg',kg=1):return vec(float(r[f])*kg,*[r[i] for i in 'xyz'])
def aux(a):return sum(part(r) for r in a)
def out(name,q):
 k,x,y,z=q
 return dict(label=name,kg=k,x=x/k,y=y/k,z=z/k,release=0)
A={r['cad_id']:r for r in read('S46-joined-ids')if r['module']in ('L24','G46 collar')}
assert len(A)==702
panels=[r for r in read('panel-mass')if r['fixture']=='0']
new=sum(part(r,'g',.001)for r in panels)
obsolete={k:r for k,r in A.items()if k[:3]in [f'Q{i}_'for i in range(4)]or k.startswith('J24_M4_')and k[-1]in'23'}
oldCore={k:r for k,r in A.items()if retire(k)}
assert len(obsolete)==36 and len(oldCore)==44
change=new-aux(obsolete.values())
swing=sum(part(r,'grams',.001)for r in read('capture-mass'))-aux(oldCore.values())
head=aux(A.values())
ee=next(part(r)for r in read('EE-contactors')if r['case']=='A' and r['GX11_beyond_D_allowance']=='2'and r['corner']=='limiting')
hub=part(A['K24_SL09_hub']);host=next(part(r)for r in read('S46-decision')if r['case']=='as_adjusted'and float(r['object_kg'])==.5)
d=[out('head S46 source',head),out('panel delta',change),out('core delta',swing)]
audit=[]
for k,v in A.items():
 audit.append(dict(id=k,kg=v['kg'],retired_by='doors' if k in obsolete else 'trial' if k in oldCore else '-',release=0))
save('lineage',audit)
for name,S in [('head geometric incl shared',head),('S46 adjusted',host),('EE47 A allowances as issued plus hub',ee+hub)]:
 for f,C in [('existing',S),('L25 panel',S+change),('L25 trial',S+change+swing),('L25 trial + mount reserve',S+change+swing+vec(.35,0,0,919))]:
    d.append(out(name+' '+f,C))
print('table kg',sum(float(r['grams']) for r in read('L24-table-mass')if not(r['id'].startswith('J24_door') or r['id'].startswith('J24_M4_')and r['id'][-1]in'23'))*.001+new[0])
save('totals',d)
def am(p,m):
 if m=='stress':return max(p+9,p/.82)
 c=[.875,.915,.925,.935,.9375,.94,.94,.94,.938,.9365]
 if p<46.08:return p+46.08*(1/.875-1)
 a=min(10,p/46.08);b=min(9,int(a));return p/(c[b-1]+(a-b)*(c[b]-c[b-1]))
def pt(p,e,r):
 t=e-.2;i=2*p/(t+math.sqrt(t*t-4*p*r));return i,t-i*r
ledger=read('EE-ledger')
phase={(q['profile'],q['phase'],q['yaw']):q for q in read('EE-phase')}
assert len(ledger)==1246
base={(q['mode'],q['route'],int(q['n']),int(q['j']),int(q['Uoc'])):float(q['U_Ah']) for q in read('EE-legs') if q['case']=='A'and q['growth']=='3'and q['extra_coil']=='0'}
rows=[];runs=[]
for E,R in [(42,.15),(45,.1),(48,.04)]:
 for name,P0,Pm in [('EE47',0,0),('lower',0,0),('s1',3,25),('s2',6,50),('s3',10,95),('current_sensitivity',10,196.8)]:
    x=defaultdict(list)
    for r in ledger:
        m=r['profile'].split('-')[0];q=phase[m,r['stage'],r['yaw']]
        yaw=int(r['yaw']);p=float(r['upper_W'])-float(q['AM_in']);t=2+float(q['arm_W'])
        if name=='EE47':
            ke,ohm,eff=(.2421,.9140945,.85)if m=='stress'else(.269,.67969,.87)
            watts=(1.5*ohm*(1.65/ke)**2+1.65*math.pi/6)/eff
            u=p+am(t+watts*yaw,m)+14*yaw/.8+3
        else:u=p+am(t,m)+(Pm if yaw else P0)/(.82 if m=='stress'else .90)+3
        i,v=pt(u,E,R);j,w=pt(float(r['drive_W'])+3,E,R)
        x[m,r['route'],int(r['legs']),int(r['leg'])].append((float(r['s'])/3600,i,j,v,w,yaw))
    seq=defaultdict(list)
    for (m,k,n,j),s in x.items():
        hours,I,J,V,W,Y=np.array(s).T
        U=I@hours;D=J@hours
        if name=='EE47':assert abs(U-base[m,k,n,j,E])<.0001
        seq[m,k,n].append((j,hours.sum()*60,U,D,min(V),min(W)))
        rows.append(dict(id=name,open_V=E,mode=m,route=k,n=n,j=j,min=hours.sum()*60,moving=Y@hours*60,U_Ah=U,D_Ah=D,Vmin=min(V),Vmax=max(V),peak_A=max(I),release=0))
    for (m,k,n),s in seq.items():
        a=sorted(s);_,H,U,D,V,W=np.array(a).T
        wait=sum(max(0,max(a[i-1][2:4])/3.75*60+30-a[i][1]) for i in range(1,n-1))
        runs.append(dict(id=name,open_V=E,mode=m,route=k,n=n,minutes=sum(H),upper_max_Ah=max(U),drive_max_Ah=max(D),margin_Ah=18-max(*U,*D),stress_margin_Ah=15.6-max(*U,*D),weak_upper=min(V),weak_drive=min(W),precharged=sum(H)+30*(n-1),two_sets=sum(H)+30*(n-1)+wait,release=0))
save('legs',rows);save('energy',runs)
print('legs,missions',len(rows),len(runs))
