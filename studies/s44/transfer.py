# SPDX-License-Identifier: MIT
"""L22 mass replacement and cross-discipline consistency, separate from rendered L21."""
import io,hashlib,zipfile,csv,sys
from pathlib import Path
arg=Path(sys.argv[1])
assert hashlib.sha256(arg.read_bytes()).hexdigest()=='9843012957d638a2fe4327ac0a73851273df9eae8c3011eb3261009ecae0e7bb'
z=zipfile.ZipFile(arg)
assert z.read('s44-final.csv')==Path('results/added.csv').read_bytes()
ids=zipfile.ZipFile(io.BytesIO(z.read('joint.zip'))).read('order.txt').decode().splitlines()
assert len(ids)==len(set(ids))==1964
centers=list(csv.DictReader(io.StringIO(z.read('centres.csv').decode())))
assert len(centers)==710
a=sum(float(r['g'])for r in centers)/1000
B=[sum(float(r['g'])*float(r[v])for r in centers)/1000 for v in 'xyz']
print('L22',a,[b/a for b in B])
r=next(x for x in csv.DictReader(open('masswork/module44.csv')) if x['group']=='L21' and x['scenario']=='mid')
w=float(r['kg']);A=[float(r[v+'_mm'])*w for v in 'xyz']
rows=[]
for n,j in [('B60','masswork/load44'),('N40','results/N40-moments')]:
    for x in csv.DictReader(open(j+'.csv')):
        if x.get('reference',x.get('case'))!='Hermes_arithmetic' or x.get('scenario','mid')!='mid' or int(x['growth'])!=1:continue
        for extra in (0,.25,.5,1):
            W=float(x['kg']);m=W-w+a+extra
            px=[(W*float(x.get(v+'_mm',x.get(v)))-A[i]+B[i]+extra*(940 if i==2 else 0))/m for i,v in enumerate('xyz')]
            h=(px[2]-300)*m/1000
            cut=max(0,m-110,h/.64)
            row=dict(pack=n,pose=x['pose'],added_head_kg=extra,kg=m,x=px[0],y=px[1],z=px[2],payload=m-60,above300_kgm=h,minimum_cut_at940_kg=cut,geometric_fit=0,release=0)
            rows.append(row)
            if extra in (0,.5)and x['pose']=='extended_half':print(n,extra,m,px[2],cut)
with open('results/L22-transfer.csv','w')as f:
    v=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
    v.writeheader();v.writerows(rows)
