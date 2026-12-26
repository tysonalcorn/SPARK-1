"""Supplement low-bay comparison, L21 receiver with protected package and R46 route reservations."""
from pathlib import Path
import sys,io,csv,zipfile,hashlib,math,tempfile
import cadquery as cq
cq.Shape._bool_op.__defaults__=(False,)
def load(name,digest):
    assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==digest
    return zipfile.ZipFile(name)
def save(n,o):
    with open(n+'.csv','w')as f:
        w=csv.DictWriter(f,list(o[0]),lineterminator='\n');w.writeheader();w.writerows(o)
l=load(sys.argv[2],'de12d34503d707fd67f1c2b77ffb9f5451e877656cee6fb5276d8765be5d2e86')
e=load(sys.argv[3],'ff3777b0500dd7bb2b40d995f6ae8af771b0be5f62dca42b52302f97fc488cce')
with tempfile.TemporaryDirectory()as d:
    f=Path(d)/'e.step'
    f.write_bytes(e.read('hardware/electrical/ee43/results/narrow.step'))
    tall,plug=cq.importers.importStep(str(f)).val().Solids()
    assert abs(tall.Volume()-185*160*310)<.1
C=zipfile.ZipFile(io.BytesIO(l.read('integration.zip')))
Q=dict(zip(C.read('order.txt').decode().splitlines(),cq.Shape.importBrep(io.BytesIO(C.read('assembly.brep'))).Solids(),strict=True))
M={r['id']:r['group']for r in csv.DictReader(open(Path(sys.argv[1])/'results'/'paired-index.csv'))}
def bb(q):
    b=q.BoundingBox()
    return (b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax)
V={k:bb(v)for k,v in Q.items() if M.get(k)not in ('02-carriers','03-battery')}
O=[];pairs=[]
def test(s,q):
    a=bb(q);n=0;h={}
    for k,b in V.items():
        if any(b[j]>=a[j+3]-.00001 or a[j]>=b[j+3]-.00001 for j in range(3)):continue
        n+=1;u=sum(abs(v.Volume())for v in q.intersect(Q[k]).Solids())
        if u>.00001:
            g=M.get(k,'upper');h[g]=1+h.get(g,0)
            pairs.append(dict(case=s,part=k,zone=g,mm3=round(u,6),release=0))
    O.append(dict(case=s,bounds=' '.join(str(round(x,3))for x in a),pairs=n,contacts=sum(h.values()),frame=h.get('01-frame',0),systems=h.get('04-systems',0),tray=h.get('05-tray',0),skin=h.get('08-shell',0),arm=h.get('06-arm',0),upper=h.get('upper',0),release=0))
    print(s,sum(h.values()),flush=True)
for stage,v in [('tall',tall),('tall plug',plug)]:test(stage,v)
for z in [460,445]:
    for dx in [0,500,-500]:
        test(f'flat Z{z} X{dx}',cq.Solid.makeBox(310+abs(dx),185,160,(-155+min(dx,0),-92.5,z-80)))
test('manual height',cq.Solid.makeBox(465,545,365,(-232.5,-272.5,0)))
save('bay43',O);save('bay-hits',pairs)
out=[]
for p,h,m in [('N40',144,11.1),('B60',150,12.5),('N60',148,16.6)]:
    for c in [0,.5]:
        r=next(r for r in csv.DictReader(open('budget.csv'))if r['pack']=='N40'and float(r['objective_at930'])==c and r['bare_base_z_sensitivity']=='103')
        hi=float(r['upper_kgm'])-.16*11.1
        for z in ([460,445,440,630] if p=='B60'else [460,365+h/2]):
            for extra,zextra in [(0,0),(1,500),(3,700)]:
                gross=float(r['kg'])-11.1+m+extra
                delta=hi+m*(z-300)/1000+extra*(zextra-300)/1000-60*.197
                out.append(dict(pack=p,objective=c,Z=z,increment=extra,Zextra=zextra,gross=round(gross,5),remaining=round(110-gross,5),Zsystem=round(300+delta*1000/gross,4),bareCGceil=round(103-delta*1000/60,4),cut_at940=round(max(0,delta/.64),4),max_pack_z_to_clear=round(z-delta*1000/m,4),release=0))
save('manual-budget',out)

