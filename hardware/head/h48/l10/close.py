"""Recreate the raised-forward study and test the compact standoff alternative."""
from optic import *


def run():
    original,replacements=staged(L9/'cad')
    new,mounts=read()
    reference=original|replacements
    current=new|mounts
    b={r['id']:np.fromstring(r['bounds_mm'],sep=' ')for r in rows(L8/'review/positions.csv')+rows(L9/'cad/register.csv')}
    for k,q in current.items():
        if k not in b:b[k]=bb(q)
    logs=[]
    for label,x,z,u,w in [('high_reference',200,742,-214,637.8),('level_reference',230,637.8,-214,637.8),
                          ('low_short',219,529.8,-214,533.8),('outboard',253,529.8,-248,533.8),('inset3',250,529.8,-245,533.8)]:
        old=label.endswith('reference')
        scene=reference if old else current
        chosen={k:q for k,q in scene.items()if b[k][2]<=max(z,w)+30 and b[k][5]>=min(z,w)-30 and k not in ('LaserF','LaserR','IO14_C1')}
        shot=rays(chosen,b)[0]
        for radius in ((350,500,1000,1500)if old else (300,325,350,400,500)):
            fine=label in ('outboard','inset3')and radius in (325,350)
            samples=1440 if fine else 360
            tally=Counter()
            for n in range(samples):
                target=vec(360*n/samples)*radius+[-8,0]
                clear=[]
                for a,h in ((x,z),(u,w)):
                    v=np.r_[target-[a,0],0.]
                    dist=np.linalg.norm(v)
                    clear.append(dist>=50 and shot([a,0,h],v,high=dist)[1]=='.')
                tally[tuple(clear)]+=1
            logs.append(dict(test=label,radius=radius,samples=samples,both=tally[True,True],fore=tally[True,False],aft=tally[False,True],neither=tally[False,False]))
            print(logs[-1],flush=True)
    emit(Q/'short.csv',logs)


if __name__=='__main__':run()
