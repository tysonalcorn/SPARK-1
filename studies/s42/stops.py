"""Surface dog travel comparison only. Independent of clamp friction. No credited retention."""
from model import *
def stops(i):
    q={}
    for sy,sz in [(-1,-1),(1,-1),(-1,2),(1,2),(0,-4),(0,-1)]:
        y,z=sy*96,Z+sz*96
        nm=f'{sy}_{sz}'
        # Documented root diameter. Root engagement and knob volumes are gauge reservations.
        q['dog'+nm]=one(xc(-72*i,(-72+17.4625)*i,y,z,26.9875).fuse(xc(-91*i,-72*i,y,z,19.81)))
        q['under'+nm]=xc(-128*i,-91*i,y,z,50)
    return q
if __name__=='__main__':
    log=[];limit=[]
    for i,n in [(-1,'back'),(1,'front')]:
        w=readin(D/(n+'.csv'),D/(n+'.zip'))
        q=stops(i)
        write(n+'-dogs',q,{k:'workholding gauge' for k in q})
        for j,(key,b)in enumerate(q.items()):
            test(log,'seat '+n,key,b,w|dict(list(q.items())[:j]))
        for k,b in only(q,'dog').items():
            y,z=(bb(b)[1:3]+bb(b)[4:6])/2
            test(log,'drop before box '+n,k,xc((-72-18)*i,130*i,y,z,27),{s:r for s,r in w.items()if s not in t and s!='worktop'})
        # Challenge in-plane sliding alone with other workholding removed. No force or lift claim.
        for lab,axis,d in [('right',(0,1,0),5.50625),('left',(0,-1,0),5.50625),('foot',(0,0,-1),18.00625),('top',(0,0,1),26.00625)]:
            for off in (-.1,.1):
                move=tuple((d+off)*v for v in axis)
                targets={k:v.translate(move) for k,v in (base|face(i)).items()}
                for k,b in only(q,'dog').items():test(limit,n+' '+lab+' '+str(off),k,b,targets)
        for k,v in w.items():
            if group.get(k)!='panel':continue
            x,y,z,X,Y,Zb=bb(v)
            j=np.sign(y)
            for err in (0,20):
                sw=slab(x+min(i*200,0)-err,X+max(i*200,0)+err,y+min(j*8,0)-err,Y+max(j*8,0)+err,z-err,Zb+err)
                test(log,'panel '+str(err),k,sw,q)
    # Keep the rejected lower pair row as a separate witness, never as hardware.
    save('bench-stops',log)
    witness=[]
    for i in [-1,1]:
        for y in (-96,96):
            v=xc(-72*i,(-72+17.4625)*i,y,Z-288,26.9875)
            test(witness,'old dog row at dz 25.90625',str((i,y)),v,{k:x.translate((0,0,25.90625))for k,x in base.items()})
    save('old-stop-row',witness);save('travel',limit)
    print(len(log),sum(r['hits']for r in log),len(limit),sum(r['hits']for r in limit))

