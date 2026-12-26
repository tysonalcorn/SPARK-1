from base47 import *
D=load((out/'S47.zip').read_bytes())
K=load((out/'EE48-moved-key.zip').read_bytes())
for r in read(Path('parts/cart_mass.csv').read_bytes()):
 if r['id'].startswith('D'):D.pop(r['id'])
D.update(K)
Q={};m=0;C=[]
for x,k in [(47,'Dfore_cover'),(-47,'Daft_cover')]:
 t=D[k]
 # Paired slots from a common centre, racetrack, keep adequate break between spoke and panel seam.
 slot=cq.Workplane('XY',origin=(x,337.5,171)).slot2D(22,11).extrude(27).val()
 Q[k]=t.cut(slot);m+=(Q[k].Volume()-t.Volume())*1.27e-6
 for t0,s in [(Q[k],1),(t,-1)]:C.append([k,s,s*t0.Volume()*1.27e-6,*t0.Center().toTuple(),0])
wr("relief-mass","id sign kg x y z release",C)
save(out/'EE48-cover.zip',Q)
D.update(Q)
print('delta',m,flush=True)
verify(D,Q,'relief-installed')
F=dict(zip([q['id']for q in read(Path('parts/receiver.csv').read_bytes())],cq.Shape.importBrep('parts/receiver.brep').Solids(),strict=True))
A={k:t for k,t in D.items()if bbox(t)[4]>325 and not k.startswith(('Dtop_','Dlid_','Dfore_cover','Daft_cover','Dbeam_screw','Dface_bar','AMrisers'))}
R=[]
for y in [0,5,6,7,8]:
 jig={'j'+k:t.translate((0,y,0))for k,t in F.items()if k not in {'screw','index','lockcheck','crosshead','coupling-121','coupling89'}and not k.startswith('cap')}
 reps={k:q for k,q in A.items()}
 for x in [-47,47]:
  k='Dwing'+str(x)+'_dog'
  for z in [0,1,2,3,4,6,8,9,10,11]:reps[k+'lift'+str(z)]=A[k].translate((0,0,z))
  for u in [0,1,4,10,18,35,50,100,175]:reps[k+'exit'+str(u)]=A[k].translate((0,u,11))
  for X in [x-5.5,x+5.5]:reps[k+str(X)]=post(X,337.5,84.5,2.55,110).fuse(post(X,337.5,18,14,66.5))
 B={k:bbox(v)for k,v in jig.items()}
 for k,t in reps.items():
  a=bbox(t);nearby=0;hits=[]
  for j,q in jig.items():
   if near(B[j],a):
    nearby+=1;v=common(q,t)
    if v>.0001:hits.append(j+' '+str(round(v,5)))
  R.append([y,k,nearby,len(hits),' '.join(hits),0])
 print(y,sum(i[3]for i in R if i[0]==y),flush=True)
wr('relief-station','receiver_shift_mm part tests hits obstacles_mm3 release',R)
