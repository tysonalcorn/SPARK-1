"""Cross study reconciliation. Alternative moments are conditional mass-point calculations."""
from paired import *
import math
def tables(n,digest):
 z=zipfile.ZipFile('inputs/SPARK-1-'+n+'-review.zip')
 assert sha(Path(z.filename).read_bytes())==digest
 return lambda file:csvs(z.read('studies/'+n.lower()+'/results/'+file+'.csv'))
S=tables('S44','5b68234932cc2e390193e97f962005e94a8d71c871726e8f0b0200230c398dc6')
G=tables('G44','c7546ed3c9a13aa1bebe99d61cd78bd3870eed482d89f5388d8a824566c8308a')
def vector(m,x,y,z):return np.array([1.,x,y,z])*m
def cg(a):return a[1:]/a[0]
def read(r,kg='kg',ev=''):
 return vector(float(r[kg]),*(float(r[k+ev]) for k in 'xyz'))
# N40 replacement in S44 subtracts B60 plus 22 details. G44 subtracts only the B60 mass.
swap=sum((1 if r['action']=='add'else -1)*read(r) for r in S('N40-crosswalk'))
print('N40 full change kg, kg mm',swap)
corr=swap+vector(1.4,50,0,322.5)
print('N40 correction vs fixed G44 arithmetic',corr)
tx={r['pack']:read(r) for r in S('L22-transfer')if r['pose']=='extended_half' and float(r['added_head_kg'])==.5}
assert max(abs(tx['B60']+swap-tx['N40']))<.001
D=tab('s44-delta');modules=tab('s44-module')
R=G('integrated_mass')
A=G('final_tasks')
moves={(q['estimate'],q['name']):q for q in G('pose_change')}
err=[];cases=[]
for r in R:
 pack,mode,base,arm,level,pose=(r[t]for t in ['pack','load','model','arm','level','pose'])
 src=next(q for q in D if q['growth']==q['extended']=='1' and q['additional_kg']=='0.5'and q['scenario']==level and q['pack']==pack and q['space']==r['berth'])
 before=read(src,'total_kg','_mm')
 prior=next(q for q in modules if q['group']=='arm_extended'and q['scenario']==level)
 a=next(q for q in A if q['estimate']==arm);p=moves[arm,pose]
 f=1.5 if arm=='adverse'else 1
 old=read(prior,'kg','_mm')+vector(.5,722.4,-265,930)+f*(vector(.18,-12.6,-265,900)+vector(.23,0,0,540))
 moving=float(a['moving'])
 payload={'tray6':(475,-263,836),'dock1012':(470,-263,780)}.get(pose,(-12.6,-265,930)) if mode=='task' else (-12.6,-265,930)
 new=vector(moving,float(p['point_x_mm']),-265,float(p['point_z_mm']))+vector(float(a['arm_total'])-moving,-12.6,-265,930)+vector(float(r['object_kg']),*payload)
 update=before-old+new
 if base=='4WD':
  update=update-vector(60,0,0,103)+vector(4*float(r['wheel']),-8,0,67.5)+vector(float(r['bay']),0,0,205)+vector(5.3,26,0,85.5)
 err.append(max(abs(update[0]-float(r['mass'])),*abs(cg(update)-[float(r[k])for k in 'XYZ'])))
 if level=='mid'and pack=='N40'and r['berth']=='fixed_centre' and (base=='Hermes'or (r['wheel']=='5'and r['bay']=='20')):
  v=update+corr
  x,y,z=cg(v)
  cases.append(dict(reference=base,pose=pose,load=mode,object_kg=r['object_kg'],corrected_kg=round(v[0],6),X=round(x,5),Y=round(y,5),Z=round(z,5),hardware_release=0))
print(len(err),'max G44 integrated kg or mm error',max(err))
assert max(err)<1e-5
put('conditional-mass',cases)
print('4WD low high mass count',sum(float(r['mass'])>110 for r in R if r['model']=='4WD'and r['berth']=='fixed_centre'))
print('N40 plus 500 g and 1,371.6 button',*[q for q in cases if q['pose']=='button1371.6'and q['load']=='common'])
# Rebuild wheel force pairs from axle equilibrium and diagonal split. Split sign is imposed.
errors=[];stat=collections.defaultdict(list)
for t in G('route'):
 row=R[int(t['row'])-1]
 X=(float(row['X'])+8)*.001;Y=float(row['Y'])*.001;Z=float(row['Z'])*.001
 m=float(row['mass']); W=m*9.80665
 hold=t['mode']=='stationary'
 F=22.2 if hold else m*.3
 horiz=X+Z*.01+F*(1.016 if hold else Z)/W
 # Joint per-axle and lateral balance in the absence of suspension data.
 A=W*(.166+horiz)/.332
 B=W-A
 left=(.236+Y)/.472
 warp=float(t['warp'])*W
 loads=np.array([[A*left+warp,A*(1-left)-warp],[B*left-warp,B*(1-left)+warp]])
 total=F+.01*W
 lhs=(F*(-.263 if hold else Y)+.01*W*Y+.236*total)/.472
 traction=max(abs(np.array([lhs,total-lhs]))/loads.min(axis=0))*1.5
 lip=.001*float(t['lip']);mu=float(t['mu']);r=.0675
 p=math.sqrt(r*r-(r-lip)**2)
 T=1.5*(p+.055*r)*loads.max()
 get=1.5*(W*.055+A*p/(r-lip))
 q=[abs(traction-float(t['mu_one_lost'])),abs(loads.max()-float(t['reaction_high'])),abs(loads.min()-float(t['reaction_low']))]
 if not hold:q.extend([abs(get/W-float(t['draw_mu'])),abs(T-float(t['torque']))])
 errors.append(max(q))
 stat[(t['mode'],mu,t['lip'])].append([traction<=mu,get<=mu*W and T<=23.6,get<=mu*B and T<=23.6,get/B if B else 1000,T,abs(lhs)*1.5*r,abs(total-lhs)*1.5*r])
assert max(errors)<1e-5
print(len(errors),'route rows and max residual',max(errors))
for k,vs in stat.items():
 x=np.array(vs)
 print(k,len(x),'one loss ideal',int(sum(x[:,0])),'full normal vs rear-only draw clear, max rear mu need, peak torque', (int(sum(x[:,1])),int(sum(x[:,2])),max(x[:,3]),max(x[:,4])) if k[0]=='parked_arm'else 'n/a','one loss side torque',np.max(x[:,5:]))
print('Energy crossover')
hours=469.3785586666667/60;eta=.85
for drop in (0,110.30134836,110.30134836/eta):
 headroom=.60*960-drop
 print('CPU Wh, traction allowance Wh and W, deficit if 643 Wh, nominal Wh required',drop,headroom,headroom/hours,643.00053884-headroom,(643.00053884+drop)/.60)
print('N40 split 1 nominal margin +35.45 Wh. Total two packs dispatch energy',.60*(960+1920))

