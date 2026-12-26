"""Static, energy, one-fault and load-factor sensitivities. Design screens only."""
from itertools import product
import csv,math,zipfile,numpy as np
from pathlib import Path
def rows(name):return list(csv.DictReader(open(name+'.csv')))
def save(name,a):
    with open(name+'.csv','w')as f:
        w=csv.DictWriter(f,list(a[0]),lineterminator='\n')
        w.writeheader();w.writerows(a)
def add(a,tag,units,v,note=''):
    a.append(dict(metric=tag,value=round(v,6),units=units,notes=note,release=0))
with zipfile.ZipFile('integrated.zip')as z:keys=z.read('order.txt').decode().splitlines()
with zipfile.ZipFile('G41-trial.zip')as z:alt=z.read('order.txt').decode().splitlines()
assert len(keys)==1033 and len(alt)==1137
assert keys[331:985]==alt[443:1097]
g={r['id']:float(r['g'])for r in rows('upper-source')}
a=[];m=[];parts=rows('installed')
for i,j,s in [(395,985,'upper'),(331,395,'collar')]:
    b=sum(g[k] for k in keys[i:j]);add(m,s+' input','g',b)
for r in rows('modified'):
    k=r['id']
    g[k]*=float(r['remaining'])/float(r['original'])
def total(t,group):return sum(float(r['grams'])for r in rows(t)if r['role']==group)
u=sum(g[k]for k in keys[395:985]);c=sum(g[k]for k in keys[331:395])
for k,v in [('revised upper',u),('revised collar',c),('bare crown',g['L_crown_plate']),('largest upper excluding crown',max(g[k]for k in keys[396:985]))]:add(m,k,'g',v,'inherited occurrence weights and material volume ratios')
for t in ['installed','G41-installed']:
    p=total(t,'primary'); h=sum(float(r['grams'])for r in rows(t)if r['role']!='primary')
    for k,v in [('primary',p),('added on torso',p+u+c),('separate support',h),('combined increment',p+u+c+h),('single loose clamp plus jack',(h-total(t,'bracket'))/2)]:
        add(m,t+' '+k,'g',v,'excludes foundation and existing peer masses')
save('mass',m)
W=5.5*9.80665
R=145*4.4482216152605
s=(total('installed','shoe')+total('installed','jack'))*9.80665/2000
for k,un,v in [('W','N',W),('F1 bracket lower conversion','N',R),('wall saddle + jack','N',s),('single side static','N',W+s),('at y50 loaded','N',W*101/102+s),('at y50 lightly loaded head reaction','N',W/102),('4.5g single reaction incl 4.5g saddle','N',4.5*(W+s)),('4.5g wall couple at 225','Nm',4.5*(W+s)*.225),('gap from differential roll 0.10deg','mm',102*math.tan(math.radians(.10))),('gap from differential roll 0.25deg','mm',102*math.tan(math.radians(.25))),('full turns TR30x4 to consume gap','turn',.25/4)]:
    add(a,k,un,v,'no bracket dynamic, off-axis or impact credit')
for plane,h,x,y in [('crown',980.7,76,111),('top beam',865,26,125),('post',208,62,125),('plate',175.3,130,130)]:
    for label,r,b,e in [('4.5g each axis',4.5*W,4.5*W,50),('S41-like 100N at top',W,100,50)]:
        # signed bolt demand with single corner missing. 100 N applied as a single resultant.
        corners=list(product([-x,x],[-y,y]));mx=0;mc=0
        for i in range(4):
            left=corners[:i]+corners[i+1:]
            A=np.linalg.inv(np.array([[1,p,q]for p,q in left]).T)
            for sx,sy in product([-1,1],repeat=2):
                rest=A@np.array([r,r*e*sx,r*e*sy])
                vary=np.linalg.norm(A[:,1:],ord=(1 if label.startswith('4')else 2),axis=1)*b*(1055-h)
                mx=max(mx,float(max(vary-rest)));mc=max(mc,float(max(rest+vary)))
        for k,v in [('lost corner opening',mx),('lost corner compression',mc)]:
            add(a,plane+' '+label+' '+k,'N',v,'increment from 5.5 kg alone at z1055 with ±50 mm in each coordinate')
add(a,'points at x0 restraint rank','of 3',np.linalg.matrix_rank([[1,0,-51],[1,0,51]]),'two vertical contacts cannot restrain moment about Y')
add(a,'remaining three stays around lost crown corner rank','of 3',np.linalg.matrix_rank([[1,76,-111],[1,-76,111],[1,76,111]]),'requires intact bolts that can resist tension')
save('loads',a)
drop=[]
for gap,stroke,factor in product([.05,.25,.5,2],[.1,.25,1],[1,4.5]):
    avg=W*factor*(1+gap/stroke)
    drop.append(dict(gap_mm=gap,arrest_mm=stroke,gravity_multiple=factor,head_avg_N=round(avg,4),linear_head_peak_N=round(2*avg,4),bracket_illustrative_N=round(2*avg+s*factor,4),above_145lb_static=2*avg+s*factor>R,release=0))
save('gap',drop)
y=[]
for radial,z,gear in product([1,math.sqrt(2)],[926,892.5],[1,1.5,3]):
    Fa=W*4.5; Fr=Fa*radial;M=Fr*(1086.5-z)+Fa*50
    E=Fr+2*M/65;assert Fa/E<=1.5
    p=E+.45*Fa; p0=E+.44*Fa
    y.append(dict(Fr_N=round(Fr,4),Fa_N=round(Fa,4),datum_z=z,overturn_Nm=round(M/1000,4),yaw_Nm=round(Fr*.05,4),Pr_N=round(p,4),P0r_N=round(p0,4),fw=gear,fs=round(20900/(p0*gear),4),release=0))
save('bearing',y)
d=[]
for typ,kg,kt,r,tc,tp in [('17 N',.665,.96,2.48,4.1,6.2),('25 N',1.144,1.92,3.46,9.4,12.4)]:
    for derate in [0,.5,.75]:
        d.append(dict(type=typ,motor_kg=kg,bearing_and_motor_kg=kg+.66,Kt=kt,phase_ohm=r,Arms=round(1.65/kt,4),Cu_cold_W=round(3*(1.65/kt)**2*r,4),test_derating_fraction=derate,available_Nm=round(tc*(1-derate),4),margin_to_1p65=round(tc*(1-derate)-1.65,4),peak_Nm=tp,release=0))
save('motor',d)
print('saved')
