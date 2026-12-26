"""Match exact S45 assembly. Check ledge access before adding stationary quarters."""
from neck import *
import pickle
D=unpack('draft');N=unpack('kit')
K=Path(sys.argv[1])
assert sha(K.read_bytes())=='b62204d3262c0a17256b0520f5e95168b5c812062b4e3aaf031b062f19f9e0ad'
S=unpack(str(K.with_suffix('')))
assert len(S)==2065 and len(D)==2013
assert set(S)-set(D)=={k for k in S if retired(k)}
assert set(D)-set(S)==set(N)
print('match',len(S),len(D),len(set(D)&set(S)))
# Confirm inherited BREP bytes, allowing shape IDs / precision changes on import.
def digest(q):
 b=io.BytesIO();q.exportBrep(b);return sha(b.getvalue())
rows=[]
for k,q in D.items():
 if k in N:continue
 v=S[k]
 d=max(abs(a-b)for a,b in zip(bb(v),bb(q)))
 p=digest(q);t=digest(v)
 same=int(p==t)
 dv=0 if same else abs(vol(q)-vol(v))
 rows.append(dict(id=k,equal_canonical_BREP=same,max_bound_error=d,volume_error=dv,release=0))
assert max(x['max_bound_error'] for x in rows)<.00001
assert max(x['volume_error']for x in rows)<.002
save('S45-reconcile',rows)
print('reconcile',sum(i['equal_canonical_BREP']for i in rows),len(rows))
Q={k:q for k,q in D.items()if k.startswith(('994-','995-','1446-','1447-'))}
w=[]
def check(case,i,step,q):
 for k,v in Q.items():
    if not overlap(bb(q),bb(v)):continue
    h=vol(q.intersect(v))
    w.append(dict(test=case,index=i,step=step,panel=k,mm3=h,release=0))
    if h>1e-4:print(case,i,step,k,round(h,1))
for i in range(4):
 p=N['J23_shell'+str(i)]
 ang=math.radians(at(i))
 for z in [901,916]:
    check('driver',i,z,rz(cx(149.1,232,0,z,3).fuse(cx(232,322,0,z,14)),at(i)))
 for t in [1,5,10,12,15,20,25,30,34,40,50,60,78,100,145]:
    check('before crown',i,t,p.translate((t*math.cos(ang),t*math.sin(ang),0)))
save('S45-ledge',w)
cache=Path('../SPARK-1-L22-review')
a=set(x['id']for x in csv.DictReader(open('obsolete.csv')))|set(x['root']for x in csv.DictReader(open('delta-index.csv')))
retire=set(x['id']for x in csv.DictReader(open(cache/'s44-retire.csv')))
visible={}
for tag in ['studio','joint','delta','S45','final']:
    with open((cache if tag in ['studio','joint']else Path())/(tag+'.dat'),'rb')as f:
        while True:
            try:k,g,h,s,v,index=pickle.load(f)
            except EOFError:break
            if tag=='studio' and (k=='1711-S25_perch' or k in retire or k.split('__')[0]in a or k.startswith(('G2_','N9_','stay_1_','stay_-1_'))):continue
            if tag=='joint'and k.split('__')[0]in a:continue
            if g.startswith('bench')or g=='vehicle_lead':continue
            if tag=='S45' and k.startswith(('land','keel')):k='S45_keel__'+k
            visible.setdefault(k.split('__')[0],[]).append((k,h,s))
print('extra',sorted(set(visible)-set(D))[:18])
print('missing',sorted(set(D)-set(visible))[:18])
save('S45-visibility',[dict(root=k,n=len(visible.get(k,[])),view=str(visible.get(k,[])),release=0)for k in D])
