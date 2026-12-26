"""Load and price screens with no approval. SI, N, mm where indicated."""
import csv,math
from itertools import product
from decimal import Decimal as D, ROUND_HALF_UP
import numpy as np
def read(n):return list(csv.DictReader(open(n+'.csv')))
def save(n,x):
    with open(n+'.csv','w')as f:
        t=csv.DictWriter(f,list(x[0]),lineterminator='\n');t.writeheader();t.writerows(x)
a=[]
for name,d,od,b,c,c0,kg in [('3515ATUU',35,95,15,17300,20900,.66),('5515ATUU',55,120,15,20100,27700,.96),('8022ATUU',80,165,22,51100,72000,2.63)]:
    for z in [898.9,913.6]:
        for r,offset,fw in product([1,math.sqrt(2)],[50,50*math.sqrt(2)],[1,1.5,3]):
            fa=5.5*9.80665*4.5;fr=fa*r;M=fr*(1086.5-z)+fa*offset
            e=fr+2*M/((d+od)/2);assert fa/e<1.5
            p=e+.45*fa;p0=e+.44*fa;fs=c0/(fw*p0)
            a.append(dict(bearing='CRBF'+name,kg=kg,z=z,Fr=round(fr,6),Fa=round(fa,6),offset=round(offset,5),fw=fw,M_Nm=round(M/1000,6),yaw_Nm=round(fr*offset/1000,6),Pr=round(p,4),P0r=round(p0,4),fs=round(fs,5),kg_bound_at3=round(fs*5.5/3,4),release=0))
save('selection',a)
for r in a:
    if r['fw']==3 and r['Fr']>310 and r['z']==898.9:print(r['bearing'],r['offset'],r['fs'],r['kg_bound_at3'])
b=[]
for code,kg,h,t,p,k,R,loss in [('QTR133-25N',.925,25.5,5.8,7.4,1.16,2.69,0),('QTR133-34N',1.346,34.5,9.8,13,2.08,4.24,0),('QTR160-17N',.665,17.5,4.1,6.2,.96,2.48,0),('QTR160-25N',1.144,25.5,9.4,12.4,1.92,3.46,0),('LSI152-29',.722,29,3.87,41.3,.865,0,(1.65/.486)**2)]:
    for f in [1,.5,.25]:
        b.append(dict(part=code,kg=kg,height=h,reference=t,peak=p,Arms=round(1.65/k,5),coldW=round(loss or 3*(1.65/k)**2*R,5),fraction=f,residual_at_1p65_Nm=round(t*f-1.65,5),release=0))
save('motors',b)
# Use CAD Z extent to bound each part mass. Do not use a CAD envelope's centroid as weighed CG.
A=read('mass')
kg=sum(float(x['g'])for x in A)/1000
z0,z1=[sum(float(x['g'])*float(x['bounds'].split()[k])for x in A)/kg/1000 for k in [2,5]]
from collections import Counter
c=Counter()
for x in A:c[x['group']]+=float(x['g'])/1000
print('new',kg,z0,z1,c)
print('moving',sum(c[r]for r in ['upper','spinning crown','spinning hub','spinning lid'])+.208)
old=read('L20')
om=sum(float(x['g'])for x in old if not x['role'].startswith('bench'))/1000
oc=sum(float(x['g'])for x in old if (not x['role'].startswith('bench')and not x['id'].startswith(('yoke_','strap_','seat_'))))/1000
paired=read('paired')
ov=sum(float(x['mm3'])*(.0027 if x['id'].startswith(('S43-spine','S43-bridge'))else .00785) for x in paired if x['id'].startswith('S43-'))/1000
print('S43',om,oc,ov,oc+ov,'improvement',1-kg/(oc+ov))
arm=1.17+.8+.38
# A 0.5m QTR133-25N lead set is 63g. Other missing mass is a sensitivity, never a quoted allowance.
# Use G43's current occurrence-based ledger, with all three bare actuator masses included once.
L={r['group']:r for r in read('installed')}
assert abs(float(L['neck']['kg'])-om)<.00001 and abs(float(L['bare-drives']['kg'])-arm)<.00001
J=read('upper')
bolts=sum(float(x['grams'])for x in J if x['category']=='post fasteners')/1000
assert abs(bolts-.02277121)<1e-6 and abs(sum(float(x['grams'])for x in J)/1000-(oc+ov+bolts))<1e-5
print('six posts',bolts,'scope paired',oc+ov+bolts,'new',kg+bolts,'with leads',kg+bolts+.063)
mass=[];cg=[]
for u in [.063,.563,1.063]:
    for r in read('budget'):
        left=float(r['residual'])+om-kg-u-bolts
        mass.append(dict(base=r['base'],pack=r['pack'],scope='after 3 arm drives',lead_and_reserve_kg=u,post_bolts=bolts,left_kg=left,with_5p938_arm=left-(5.938-2.35),release=0))
    for r in read('installed_balance'):
        k=r['neck_arm_post_bound']
        z=z0 if k=='z0'else z1
        R=float(r['overturning_budget_kg_m'])+om*(float(L['neck'][k])-300)/1000-kg*(z-300)/1000-u*(950-300)/1000-bolts*(874.25-300)/1000
        M=float(r['kg'])-om+kg+u+bolts
        cg.append(dict(pack=r['pack'],bound=k,deck=277+int(r['added_height']),new_neck_kg=kg,neck_z=z,extra=u,partial_kg=M,room_kg_m=R,partial_z=300-1000*R/M,max_kg_at_800=R*2,max_kg_at_600=R/.3,release=0))
save('limits',mass);save('balance',cg)
print('G43',[(r['base'],r['left_kg'])for r in mass if r['pack']=='N60' and r['lead_and_reserve_kg']==.063])
print('G43 N60',[(r['deck'],r['room_kg_m'],r['max_kg_at_800'])for r in cg if r['extra']==.063 and r['pack']=='N60'and r['bound']=='z1'])
# Comparative reactions under a full-rank, equally stiff bilateral connection.
# A missing station is removed, all other reactions may be tensile or compressive.
js=[]
for name,m,z,p in [('post',kg+1.063+bolts,865,[(x,125)for x in [-62,62]]+[(x,-125)for x in [-72,-52,52,72]]),('bridge',kg+1.063,877.7,list(product([-66,66],[-46,0,46]))),('plate',2.50,968,list(product([-37.5,37.5],repeat=2))),('grid',5.65,955,list(product([-112.5,112.5],repeat=2)))]:
    for loss in range(-1,len(p)):
        pts=[pt for i,pt in enumerate(p) if i!=loss]
        inv=np.linalg.pinv(np.array([[1,x,y]for x,y in pts]).T)
        for acc,tool in [(1,0),(1,100),(4.5,0)]:
            f=acc*m*9.80665
            zf=1086.5 if name in ('post','bridge')else 1219.2
            moment=f*50+((zf-z)*f if acc>1 else 0)
            dev=moment*np.linalg.norm(inv[:,1:],axis=1,ord=1)+tool*(1219.2-z)*np.linalg.norm(inv[:,1:],axis=1)
            R=inv[:,0]*f
            js.append(dict(joint=name,lost=loss,assumed_kg=m,g_each=acc,tool=tool,tension=max(0,max(dev-R)),compression=max(dev+R),release=0))
save('reactions',js)
for n in ['post','bridge','plate','grid']:
    print(n,[round(max(v['tension']for v in js if v['joint']==n and v['g_each']==u and v['tool']==t),3)for u,t in [(1,0),(1,100),(4.5,0)]])

# R46 conditional low-bay comparison. Replace its head only and recompute the full first moment.
Q={r['group']:r for r in read('trade')}
mold=float(Q['head']['kg']);assert abs(mold-om)<1.e-6
tr=[]
for tag,p,b in [('N40',11.1,460),('N50',13.8,460),('N60',16.6,460),('N60',16.6,554)]:
    for misc,objectkg,basez in product([10,15],[0,.5],[85,100,120]):
        full=60+float(Q['dry']['kg'])-mold+kg+bolts+.063+p+misc+objectkg
        hi=float(Q['dry']['moment_high_kgm_about_300mm'])-float(Q['head']['moment_high_kgm_about_300mm'])+kg*(z1-300)/1000+bolts*.57425+.063*.650+p*(b-300)/1000+misc*.150+objectkg*.630
        adverse=hi-60*(300-basez)/1000
        tr.append(dict(pack=tag,bay_z=b,open_kg=misc,load=objectkg,baseZ=basez,gross=round(full,5),residual_to_110kg=round(110-full,5),upper_moment=round(hi,5),total_Z_high=round(300+adverse*1000/full,5),required_baseZ_max=round(300-hi*1000/60,5),further_cut_at_940=round(max(0,adverse/.64),5),release=0))
save('hermes',tr)
print([x for x in tr if x['pack']=='N60'and x['bay_z']==460 and x['baseZ']==100])
floor=sum(c[k]for k in ('spinning crown','upper','motor','support','guard','collar foot'))+.96+.063+bolts
print('subtotal floor, target, gap',floor,om-3.50,floor-(om-3.50))
