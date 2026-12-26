"""L28-F low-cost unpowered geometry. Keyed safety ledge separate from six stand-offs."""
from carrier import *
V=unpack('raised-clearance')
D=unpack('locked')
H={k:q for k,q in D.items() if k.startswith(('tiefoot','column','lip','topflat')) or k in ('ledge','roof')}
M=[]
def add(k,t,mat='Al'):
 q=t.clean()
 assert q.isValid() and len(q.Solids())==1,k
 H[k]=q.Solids()[0];p=q.Center()
 M.append(dict(id=k,g=vol(q)*(.0027 if mat=='Al'else .00785),basis=mat,x=p.x,y=p.y,z=p.z,box=brief(q),release=0))
# integral raised bosses. Simplify retained Y plate by replacing old recesses with solid stock at the six stations.
b=D['foot'];u=ring(19,68,968.7,980.7)
for j,(x,y)in enumerate(station(59,6,30)):
 b=b.fuse(cz(x,y,865,884,8))
 b=bore(b,x,y,870,885,3)
 u=bore(bore(u,x,y,967,982,3.4),x,y,974,981,5.65)
 add('tie_'+str(j),cap(x,y,974,3,6,100,5,5.11),'steel')
 add('pipe_'+str(j),ring(3.5,8,884,968.7).translate((x,y,0)))
u=drill(u,30,968,983,2,6,30)
u=drill(u,43,968,983,10,6,0)
add('compact_cap',u);add('fixed_base',b)
Q={k:q for k,q in V.items()if k not in D}
J={r['id']:r for r in rows('carrier-mass')}
for k,q in H.items():
 if k in J:
    p=q.Center();r=J[k]
    M.append(dict(id=k,g=vol(q)*(.0027 if r['basis']=='Al' else .00785),basis=r['basis'],x=p.x,y=p.y,z=p.z,box=brief(q),release=0))
print('mass',len(H),sum(r['g']for r in M))
save('fixed-weight',M)
export('inert',H);save_cad('inert',H)
A=[]
for i,(x,y) in enumerate(station(59,6,30)):
 for stage in ('insertion','bit','closed'):
    t=cz(x,y,974,1090,5.35).fuse(cz(x,y,874,974,3))if stage=='insertion'else cz(x,y,980,1090,4).fuse(cz(x,y,1090,1210,12))
    P=Q|H if stage=='closed'else {k:q for k,q in H.items()if k!='roof'and not k.startswith('topflat')}
    audit(A,stage,'tie_'+str(i),t,P,('tie_'+str(i),))
save('fixed-tools',A)
check(Q,H,'fixed-fit')
