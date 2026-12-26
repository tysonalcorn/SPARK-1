"""Detached eye and head, commercial master and tool adapter. No robot or trial tower."""
from core import *
with zipfile.ZipFile('table.zip')as z:
    D=dict(zip(z.read('order.txt').decode().splitlines(),cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids(),strict=True))
rows={r['id']:dict(role='upper',g=r['g'])for r in csv.DictReader(open('upper-source.csv')) if r['action']=='upper' and r['id']!='L_crown_plate'}
rows.update({r['id']:dict(role='spinning crown',g=r['mass_g'])for r in csv.DictReader(open('mass.csv')) if r['group']=='spinning crown'})
H={k:D[k]for k in D if k in rows}
assert len(H)==596
# Z918.2 is a supported ISO robot flange boundary. -K lies below -A, no slip ring or motion.
P=cz(0,0,964.7,980.7,55.5).fuse(cz(0,0,960.7,964.7,19.99))
# Conservative plan keep-outs around center, larger than rectangular catalog envelope to allow asymmetry.
A=box(-51,51,-41,41,946.7,964.7).cut(cz(0,0,959.7,965,20.0125))
K=box(-54,54,-42,42,918.2,946.7).cut(cz(0,0,918,922.2,20))
R=cz(0,0,900,918.2,50).fuse(cz(0,0,918.2,921.2,19.975))
M={};check=[]
def assess(step,k,q,env):
    hit=[]
    for j,v in env.items():
        if k!=j and overlap(bb(q),bb(v)):
            w=vol(v.intersect(q))
            if w>1.e-6:hit.append((j,w))
    check.append(dict(step=step,id=k,obstacles=len(env),hits=len(hit),other=' '.join(n for n,v in hit),mm3=round(sum(v for n,v in hit),6),release=0))
for i in range(6):
    x,y=(f(math.radians(60*i+30))*30 for f in [math.cos,math.sin])
    P=P.cut(cz(x,y,969.2,982,2))
# Through faces receive only directional clearance gauges. Use the specified mounting method from the manual.
for i in range(4):
    x,y=(f(math.radians(90*i+45))*31.5 for f in [math.cos,math.sin])
    P=P.cut(cz(x,y,964,977.7,3));R=R.cut(cz(x,y,904,919,3))
    A=A.cut(cz(x,y,946,965,3.3)).cut(cz(x,y,946,952.7,5.25))
    K=K.cut(cz(x,y,918,947,3.5)).cut(cz(x,y,939.9,947,5.5))
    M['tool_axis_'+str(i)]=cz(x,y,952.7,974.7,3).fuse(cz(x,y,946.9,952.7,4.95))
    M['master_axis_'+str(i)]=cz(x,y,907.9,939.9,3).fuse(cz(x,y,939.9,945.9,5))
P=P.cut(cz(31.5,0,964,975.2,3));A=A.cut(cz(31.5,0,955.7,965,3))
M['clock_dowel']=cz(31.5,0,958.7,974.7,3)
M['adapter_disc']=P.clean()
M['tool_063_A']=A.clean()
M['master_063_K']=K.clean()
M['support_boundary']=R.clean()
for k,q in M.items():
    assert q.isValid()and len(q.Solids())==1
    assess('coupled',k,q,M|H)
for k,q in M.items():
    if '_axis_'in k:
        x,y,z,X,Y,Z=bb(q);x=(x+X)/2;y=(y+Y)/2
        if k.startswith('tool'):
            assess('open tool side inverted before insertion',k,cz(x,y,820,z,4.5),{j:p for j,p in M.items()if j.startswith(('adapter','tool_'))})
            assess('late',k,cz(x,y,820,z,4.5),M)
        else:
            assess('open master before coupling',k,cz(x,y,Z,1080,4.5),{j:p for j,p in M.items()if j.startswith(('support','master_'))})
            assess('late',k,cz(x,y,Z,1080,4.5),M)
for k,q in H.items():
    if k.startswith('mount_'):
        x,y,z,X,Y,Z=bb(q)
        assess('bare crown M4 driver',k,cz((x+X)/2,(y+Y)/2,984.7,1110,2.5),M|{'crown':H['crown']})
# Bound the 134.1 arm motion in the coupled height plus 12.5 mm above the master body.
assess('lever reserve only against attached structure','lever',cz(0,0,918.2,959.2,140),H|{'disc':M['adapter_disc'],'support':M['support_boundary'].intersect(cz(0,0,899,918.2,55))})
for e in [.01,.03]:
    assess('pilot translation '+str(e),'disc',P.translate((e,0,0)),{'tool':A})
save('dock-access',check)
export('dock',M|H)
save_cad('adapter',{'adapter_disc':P.clean()})
kg=sum(float(rows[k]['g'])for k in H)/1000
metal=vol(P)*.0000027
print('coupled',len(H)+len(M),'upper',kg,'disc',metal,'incl A and 0.06 kg loose fasteners',kg+metal+.33)
print([(r['step'],r['hits'])for r in check if r['hits']])
