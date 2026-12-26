"""Bridge checks for EE49 snapshot, retaining source IDs and aborted mission flags."""
from pathlib import Path
import csv,hashlib
def rows(n):return list(csv.DictReader(open(n+'.csv')))
def save(n,A):
 with open(n+'.csv','w')as f:
    w=csv.DictWriter(f,list(A[0]),lineterminator='\n');w.writeheader();w.writerows(A)
for r in rows('pins'):assert hashlib.sha256(Path(r['file']).read_bytes()).hexdigest()==r['sha256']
c=[];d={}
for r in rows('EE49-legs'):
 if r['upper']=='prior':continue
 k=tuple(r[s]for s in ['tag','upper','condition','Rph','mode','route','legs'])
 d.setdefault(k,[]).append(r)
for r in rows('EE49-mission'):
 if r['upper']=='prior':continue
 k=tuple(r[s]for s in ['tag','upper','condition','Rph','mode','route','legs'])
 q=d[k];assert len(q)==int(r['legs'])
 done=all(int(w['full_trace'])for w in q)
 mn=min(float(w['minU'])for w in q)
 if done:assert abs(max(float(w['UA'])for w in q)-float(r['U']))<1e-5
 c.append(dict(r,minU_seen=mn,bare_44V_screen='incomplete' if not done else 'fails' if mn<44 else 'floor_only'))
save('EE49-head',c)
print(len(c),sum(r['bare_44V_screen']=='fails'for r in c))
