# SPDX-License-Identifier: MIT
from localcad import *
D=load('lower.zip')
T=load(sys.argv[1])
assert hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest()=='62f95c6e06907a93e47697e094257520c282d3dd682c2a2aa7cb90fc7081482b'
assert len(T)==16 and not set(T)&set(D)
checks=[]
cache={k:bb(v) for k,v in (D|T).items()}
for k,t in T.items():
 a=cache[k]
 assert all(a[i]>w and a[i+3]<q for i,(w,q) in enumerate(zip((-326,-520,135),(326,520,402)))),a
 for j,v in D.items():
  if not near(a,cache[j]):continue
  u=sum(abs(g.Volume())for g in t.intersect(v).Solids())
  checks.append([k,j,round(u,6)])
 D[k]=t
write('seats_new','part other common_mm3',checks)
print(len(checks),[r for r in checks if r[-1]>.0001])
