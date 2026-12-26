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
 for t in [.1,.4,.8,1.1,1.25,1.4,1.6,1.8,2.2,2.6,3,5,8,12,16,22,30,42,56,78,100,124,150,176,200]:
    delta=tuple(map(float,e*t+np.array([0,0,-min(1.1,.90*t)])))
    a=p.translate(delta)
    if t<10:screen(i,'drop',delta,a,N|S)
    if i>=2 and t>=5:screen(i,'vehicle',delta,a,ob)
    if i>=1:screen(i,'table rear',delta,a,B)
 save('dogleg',out)
 print(i,len(out),flush=True)
