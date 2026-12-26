"""Interchangeable static key and limited stop covers. Same lip attachment as the blank continuous version."""
from carrier import *
def tag(a,angle):
 return turn([(95.0,959.7),(101,959.7),(101,967.1),(95.0,967.1)],a-angle,a+angle)
def variants(V):
 T={}
 for name,travel in [('park',0),('limited',40)]:
    t=V['ledge']
    for j in [0,3]:
        a=posts[j]
        t=t.cut(tag(a,2.65+travel))
        q=V['lip_'+str(j)].fuse(rz(box(95.6,100,-4,4,960.7,967.5),a)).clean()
        T['dog_'+str(j)]=q.Solids()[0]
    T[name]=t.clean().Solids()[0]
 return T
def pick(D,T,mode):
 v=D.copy()
 if mode!='blank':v.update({'ledge':T[mode],'lip_0':T['dog_0'],'lip_3':T['dog_3']})
 return v
if __name__=='__main__':
 D=unpack('carrier');T=variants(D);export('options',T)
 P=pick(D,T,'park')
 save_cad('locked',P);export('locked',P)
 Q=pick(D,T,'limited')
 save_cad('limited',Q);export('limited',Q)
 # Separate metal key collisions at the carrier in equivalent 180 degree sectors.
 E=[]
 for mode in ['park','limited','blank']:
    V=pick(D,T,mode); lip={k:q for k,q in V.items() if k.startswith('lip_')}
    # 4 opposing sectors, key faces on two only
    for angle in ([0,.1,.2,.25,.30,.40,1]if mode=='park' else [0,20,30,38,40,40.15,40.25,40.30,40.40,41,43] if mode=='limited' else [0,1,21,45,75,90,135,165,180,270,326,360,720]):
        for s in [-1,1]:
            q=rz(V['ledge'],s*angle)
            vals={k:vol(q.intersect(j))for k,j in lip.items()}
            E.append(dict(mode=mode,deg=s*angle,blocks=sum(v>1.e-5 for v in vals.values()),mm3=sum(vals.values()),release=0))
 save('dog-angle',E)
 F=[]
 for mode in ['park','limited','blank']:
    V=pick(D,T,mode)
    for z in [0,.5,.7,.8,.9,-.5,-.7,-.8,-.9]:
        p=V['ledge'].translate((0,0,z))
        S={k:j for k,j in V.items()if k.startswith(('column_','lip_'))}
        vals={k:vol(p.intersect(q))for k,q in S.items()}
        F.append(dict(mode=mode,mm=z,contacts=sum(x>1.e-6 for x in vals.values()),mm3=sum(vals.values()),release=0))
 save('axial',F)
