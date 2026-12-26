# SPDX-License-Identifier: MIT
from localcad import *
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
s,g=sys.argv[1:3]
assert digest(s)=='70772036e3aba338971540f8f2e038910d70fc0bcb636e705dd1d5c0b4af9fc8'
assert digest(g)=='58b40cb753494d4b8cce69b0f10ccc24ce212d967f26e827e07586203b6ed4b3'
z=zipfile.ZipFile(g);pref='studies/g46/results/'
def get(n):return list(csv.DictReader(z.read(pref+n+'.csv').decode().splitlines()))
def pack(n):return dict(zip((t['id'] for t in get(n)),cq.Shape.importBrep(io.BytesIO(z.read(pref+n+'.brep'))).Solids(),strict=True))
def retire(k):return k.startswith('W9_') and (k.endswith(('_sweep','_crown','_heel_flash'))or k[5:]=='flash')
Q=load(s);P={k:v for k,v in pack('side_pack').items()if '_cover' not in k}
R={k:v for k,v in Q.items()if retire(k)}
assert len(Q)==2035 and len(R)==16 and len(P)==32,(len(P),len(R))
D={k:v for k,v in Q.items()if k not in R and k not in P}
assert 'W9_L_nose_flash' in D and 'W9_R_nose_flash' in D
cache={k:bb(v)for k,v in (D|P|R).items()}
checks=[]
def check(tag,key,v,against):
 a=bb(v)
 for k,q in against.items():
  if not near(a,cache[k],-.00001):continue
  u=sum(abs(t.Volume()) for t in v.intersect(q).Solids())
  checks.append([tag,key,k,round(u,7)])
  if u>.0001:print('HIT',checks[-1],flush=True)
T=D.copy()
for k,v in P.items():
 check('seat',k,v,T);T[k]=v
print('seat',len(T),len(checks),flush=True)
write('seat','stage part other common_mm3',checks)
for k,v in P.items():check('retired',k,v,{n:w for n,w in R.items()if n.endswith('flash')})
fixed={k:t for k,t in P.items()if not k.endswith(('1290','space'))}
for k,t in pack('rack_tools').items():
 check('late',k,t,D|fixed)
 check('early',k,t,{j:v for j,v in D.items() if not j.startswith(('P9','W9','T8','T9','S9_cap'))}|fixed)
for suffix,Y in [('L',177),('R',-505)]:
 v=cq.Solid.makeBox(330,328,127.99,(-165,Y,205.01))
 f={j:w for j,w in fixed.items()if '_M4_'not in j and not j.endswith('_tray')}
 check('lateral',suffix,v,D|f)
 check('old_lateral',suffix,v,{n:w for n,w in R.items()if n.endswith('flash')})
 for h in [.25,1,2]:
  w=cq.Solid.makeBox(330+2*h,328+2*h,127.99+h,(-165-h,Y-h,205.01))
  check('lateral_growth_'+str(h),suffix,w,D|f)
write('checks','stage part other common_mm3',checks)
save('lower.zip',{k:v for k,v in T.items()if near(bb(v),(-326,-520,135,326,520,402))})
write('centres','id oldmm3 mm3 x y z',[[k,Q[k].Volume(),v.Volume(),*v.Center().toTuple()]for k,v in P.items()if k in Q])
