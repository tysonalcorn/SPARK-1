"""Quantify the maximum available moment after removing specified groups, without treating empty space as a functioning neck."""
from vehicle import *
f=Path(sys.argv[1])/'SPARK-1-L20-review.zip'
assert h(f)=='0de991e3a5cac46e53a57416b94554a4f6b4e0521c21e22ebd2f90ce52ba5878'
l={'L20-'+r['id']:r['role']for r in table(zipfile.ZipFile(f),'all-mass.csv')}
U={r['id']:float(r['grams'])/1000 for r in read(D/'upper.csv')}
B={r['id']:list(map(float,r['bounds'].split()))for r in read(D/'paired-index.csv')}
group=Counter();mom=Counter()
for r in read(D/'upper.csv'):
    n=r['id'];role=l.get(n,r['category'])
    group[role]+=U[n];mom[role]+=U[n]*(B[n][5]-300)/1000
save('upper-groups',[dict(group=k,kg=round(group[k],6),upper_kgm=round(mom[k],6),release=0)for k in group])
t=[]
for names in [('bridge','wing hardware','drive foot','motor'),('bridge','wing hardware','drive foot','motor','race','spinning hub'),('bridge','wing hardware','drive foot','motor','race','spinning hub','frame','spinning lid','spinning crown')]:
    dm=sum(group[k]for k in names);dq=sum(mom[k]for k in names)
    for r in read(D/'hermes.csv'):
        if r['account']!='S43' or float(r['other'])!=10 or float(r['reduction_assumed']) or float(r['object'])!=.5:continue
        for h0 in [80,100,120]:
            capacity=60*(300-h0)/1000-float(r['upper_moment_kgm'])+dq
            t.append(dict(pack=r['pack'],object_kg=.5,base_z=h0,delete_for_comparison_only=' + '.join(names),removed_kg=round(dm,5),removed_kgm=round(dq,5),balance_kgm=round(capacity,5),replacement_limit_at940_kg=round(capacity/.64,5),release=0))
save('moment-target',t)
print([r for r in t if r['pack']=='N60'and r['base_z']==100])

