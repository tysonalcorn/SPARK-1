"""Three-step guard removal, with fixed post, screw and lip probes."""
from neck import *
V=unpack('joint')
N=unpack('kit')
B=read('rear')
keep={k:q for k,q in V.items()if bb(q)[5]>891.89 and bb(q)[2]<978.41 and k not in N}
# Do not ignore the arm or the actual body. AABB+radial barrier to accelerate expensive checks.
ob={k:q for k,q in keep.items()if not k.startswith(('H12_M3_','H9_LCD_M3','H9_return_M3'))}
S={k:q for k,q in keep.items() if k not in ob}
for k,q in list(ob.items()):
 x,y,z,X,Y,Z=bb(q)
 if math.hypot(max(abs(x),abs(X)),max(abs(y),abs(Y)))<110:del ob[k]
print('arm+host check',list(ob))
out=[]
def screen(i,stage,delta,q,pool):
 hits=[]
 for k,w in pool.items():
    if not overlap(bb(q),bb(w)):continue
    a,b,z,A,B,Z=bb(w)
    if math.hypot(max(abs(a),abs(A)),max(abs(b),abs(B)))<112:continue
    v=vol(q.intersect(w))
    if v>.0001:hits.append((k,round(v,4)))
 out.append(dict(i=i,stage=stage,delta_mm=' '.join(map(str,delta)),n=len(pool),hits=len(hits),detail=str(hits),release=0))
 if hits:print(i,stage,delta,hits[:2])
for i in [0,2,1,3]:
 k='J23_shell'+str(i);p=N.pop(k);N.pop('J23_low'+str(i));N.pop('J23_high'+str(i))
 e=np.array([1,1,0])*np.array([[1,1,0],[-1,1,0],[-1,-1,0],[1,-1,0]][i])
 for t in [.25,1.]:
    delta=tuple(e*t)
    screen(i,'break',delta,p.translate(delta),N|S if t<1.0 else N)
 for t in [.25,.5,.75,1,1.5,2.8,6]:
    delta=tuple(e*(1+t)+np.array([0,0,-min(2.1,.77*t)]))
    screen(i,'lower',delta,p.translate(delta),N|S)
 for t in [0,2,5,9,14,22,32,42,56,78,100,124,150,176,200]:
    delta=tuple(e*t+np.array([0,0,-2.1 if t>=4 else -.77*max(t-1,0)]))
    a=p.translate(delta)
    screen(i,'vehicle',delta,a,ob if i>=2 else {})
    screen(i,'table rear',delta,a,B)
 save('egress',out)
 print(i,len(out),flush=True)
