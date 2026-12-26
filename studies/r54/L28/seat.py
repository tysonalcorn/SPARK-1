from anchor import *
def driver(q,k):
 x,y,z,X,Y,Z=bb(q);a=(x+X)/2;b=(y+Y)/2
 if k.startswith(('disk_','tiefoot_','br_','foot_')):
    shank=cz(a,b,z-106,z,3.2 if k.startswith('disk')else 3.85)
    grip=cz(a,b,z-200,z-106,12)
 else:
    shank=cz(a,b,Z,Z+106,3.85 if k.startswith(('U24','outer','inner'))else 3.1)
    grip=cz(a,b,Z+106,Z+200,12)
 return shank.fuse(grip)

H=unpack('inert')
P=unpack('raised-clearance')
D=unpack('carrier')
Q={k:q for k,q in P.items() if k not in D}
bare={k:q for k,q in Q.items() if not k.startswith('J24_') and bb(q)[2]<875}
A=[]
for id,core in [('fixed',H),('keyed',unpack('locked'))]:
 for k,t in Q.items():
    if k.startswith(('mount_M4_','U24_neck')):
        deck=k.startswith('U24')
        early=bare|{n:v for n,v in core.items() if n in ('foot','fixed_base') or n.startswith(('column','tiefoot'))} if deck else core|{n:v for n,v in Q.items()if n.startswith('mount_M4_')}
        for label,pool in [('bare',early),('closed',core|Q)]:
            audit(A,id+'_'+label,k,driver(t,k),pool,(k,))
save('seat-access',A)
