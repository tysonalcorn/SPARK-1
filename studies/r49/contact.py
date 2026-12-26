"""R49 cross-source consistency and contact sensitivity. Capability is unqualified."""
from s45 import *
e=source('SPARK-1-EE46-review.zip','b8b26bab458fc028f82e3b27d27b244fb20979f540132eec37e2b8e796cb25ae')
snap=source('SPARK-1-EE46-inputs.zip','1bc1e25a1f115f00b5fe2d4f2fab4088db630c99d20f3a9431ee4a3d27f211f2')
inert=source('SPARK-1-EE46-inert.zip','341bc3c9f2fc725691437a7895e01a3f3fffe8486c7d9adf4416324fbd5c22b6')
for arc,root,n,file in [(s,'studies/s45/','results/joint.zip','joint.zip'),(s,'studies/s45/','load/cases.csv','cases.csv')]+[(l,'',n+'.csv','l23-'+n+'.csv')for n in ('peak','integration','mission','temperature')]+[(g,'studies/g45/results/',n,n)for n in ('pod.brep','pod.csv','access.brep','access.csv','support_mass.csv')]:
 assert arc.read(root+n)==snap.read('snap/'+file),n
print('11 EE46 source identities checked directly against S45, G45 and L23.')
ids=inert.read('order.txt').decode().splitlines()
assert len(ids)==len(set(ids))==2024 and not any(n.startswith('J23_shell')for n in ids)
assert len(cq.Shape.importBrep(io.BytesIO(inert.read('assembly.brep'))).Solids())==2024
print('EE46 BREP 2024. Old N9 entries',sum(n.startswith('N9_')for n in ids),'J23 shell entries',sum(n.startswith('J23_shell')for n in ids))
def ee(n):return table('hardware/electrical/ee46/tables/'+n+'.csv',e)
def xyz(r,k='kg'):return [float(r[i])for i in [k,'x','y','z']]
c=table('studies/g45/results/collar_ledger.csv',g)[0]
w=next(r for r in ee('updated_mass')if r['pose']=='park'and float(r['wheel'])==5 and float(r['bay'])==20 and r['head']=='schedule')
choices={'G45 L23 N40':xyz(c,'total'),'EE46 L23 H20':xyz(w)}
for name,(m,x,y,z)in choices.items():
 F=(x+202)/378
 R=(236-y)/472
 W=m*9.80665
 mx=min(F,R)
 crit=(23.6/(1.5*W)-.055*.0675/4)/math.sqrt(.00635*(.135-.00635))
 request=lambda v:1.5*W*(v*math.sqrt(.00635*(.135-.00635))+.055*.0675/4)
 v=(crit+mx)/2
 print(name,'kg x y z',m,x,y,z)
 print('Corner load cutoff / nonnegative upper / midpoint',crit,mx,v,'Nm',request(v),'FR FL RR RL in N',*[round(n*W,3)for n in (v,F-v,R-v,1-F-R+v)])
 print('Support loss outside triangle FR FL mm',*[round(2*f/math.hypot(1/189,1/236),3)for f in (F+R-1,F-R)])
 print('Longitudinal zero-sum moment cap vs lateral scrub sensitivity Nm',.45*W*.236*2*min(R,1-R),.6*W*.189)
 print('Aggregate mass limit in this 6.35 mm corner screen if share may reach upper, constant CG kg',m*23.6/request(mx))

