"""Validate named changes without merging alternatives."""
import csv,hashlib,zipfile
from pathlib import Path
def names(n):return set(zipfile.ZipFile(n+'.zip').read('order.txt').decode().splitlines())
def read(n):return list(csv.DictReader(open(n+'.csv')))
A=names('S46');assert len(A)==2035
out=[]
for group,file,expected,output in [('doors','panels',2047,'reference'),('trial','capture',2024,'alternative')]:
 old={r['id']:r for r in read('lineage') if r['retired_by']==group}
 new={r['id']:r for r in read('panel-mass' if group=='doors' else 'capture-mass') if r.get('fixture','0')=='0'}
 assert set(old)<=A and set(new)==names(file)
 A-=set(old)
 assert not set(new)&A
 A|=set(new)
 assert len(A)==expected and A==names(output)
 for o,v in old.items():out.append([group,'remove',o,'S46.zip',-float(v['kg']),0])
 for k,v in new.items():out.append([group,'add',k,file+'.zip',float(v.get('g',v.get('grams')))*.001,0])
 print(group,len(A),sum(t[4] for t in out if t[0]==group))
assert {'post1','post_h1'}<=A
with open('S47-delta.csv','w')as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['group','action','id','from','kg_delta','release']);w.writerows(out)
