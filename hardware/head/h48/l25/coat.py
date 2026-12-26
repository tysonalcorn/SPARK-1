import pickle
from neck import *
D=unpack('table');P=unpack('pickup')
with open('coat.dat','wb') as f:
 def part(k,q,g,h,c):
    v,t=q.tessellate(.015,.082)
    pickle.dump((k,g,h,c,np.array([w.toTuple()for w in v],dtype='f'),np.array(t,dtype='i')),f,protocol=5)
 for k,q in (D|P).items():
    if k.startswith('L')and k[1:3]in ('0_','1_','2_','3_'):
        g='shoe' if k in P else 'new'
        if k in P and not k.startswith('L3_'):continue
        if k.endswith('_panel'):
            for z,Z,c in [(918,929,'20355A'),(929,932,'FB7615'),(932,963,'152334'),(963,965.1,'8B9BAE'),(965.1,976,'20355A')]:
                part(k+str(z),q.intersect(box(-180,180,-180,180,z,Z)),g,True,c)
        else:part(k,q,g,True,'138783' if 'shoe'in k else '8796A2' if 'rail' in k else '303D4D')
