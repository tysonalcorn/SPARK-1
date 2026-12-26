from neck import *
import pickle
N=unpack('capture');P=box(-230,230,0,230,800,1050)
def part(k,q,c):
 q=rz(q,-45).intersect(P)
 if vol(q)<1e-6:return
 v,t=q.tessellate(.009,.065)
 pickle.dump((k,'cut',False,c,np.array([w.toTuple()for w in v],dtype='f'),np.array(t,dtype='i')),f,protocol=5)
with open('section.dat','wb')as f:
 for k,q in N.items():
    c='B5BFCA'
    if k.startswith('post'):c='307670'
    if k in ('slinger_crown','hat'):c='E98930'
    if k in ('yoke','catch'):c='24A390'
    if k.startswith('80H'):c='203B66'
    part(k,q,c)
