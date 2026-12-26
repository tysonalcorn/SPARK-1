"""Second, mutually exclusive review. Copy delivered S43 + L21 inputs to directories specified in the README."""
from pathlib import Path
import sys,csv,zipfile,io,hashlib
sys.path.insert(0,str(Path(sys.argv[1]).resolve()))
import cadquery as cq
def bb(v):
    r=v.BoundingBox()
    return (r.xmin,r.ymin,r.zmin,r.xmax,r.ymax,r.zmax)
def readorder(a):
    t=zipfile.ZipFile(a)
    return dict(zip(t.read('order.txt').decode().splitlines(),cq.Shape.importBrep(io.BytesIO(t.read('assembly.brep'))).Solids(),strict=True))
outer=Path(sys.argv[2]);assert hashlib.sha256(outer.read_bytes()).hexdigest()=='de12d34503d707fd67f1c2b77ffb9f5451e877656cee6fb5276d8765be5d2e86'
z=zipfile.ZipFile(outer)
def rows(n):return list(csv.DictReader(io.StringIO(z.read(n+'.csv').decode())))
def save(n,t):
    with open(n+'.csv','w') as f:
        w=csv.DictWriter(f,list(t[0]),lineterminator='\n');w.writeheader();w.writerows(t)
S=Path(sys.argv[1])/'results'
for k,n in [('S43.zip','coexistence.zip'),('S43.csv','spine-index.csv'),('paired.csv','paired-index.csv'),('upper.csv','upper.csv')]:
    assert z.read(k)==(S/n).read_bytes()
print('input bridge matched',flush=True)
P=readorder(io.BytesIO(z.read('integration.zip')))
r={a['id']:a for a in rows('paired')}
a={x['id']:x for x in rows('mass')}
assert len(P)==1962 and len(a)==715 and not set(a)&set(r)
assert len(set(r)&set(P))==1247 and len(set(r)-set(P))==730
mass=0;hi=0;low=0;out=[];M5=0;tip=0
for k,v in P.items():
    b=bb(v);tip=max(tip,b[5]);g=0
    if k in a:
        role=a[k]['group'];g=float(a[k]['g']);ref=a[k]
    else:
        role='unchanged';ref=r[k]
        assert abs(float(ref['mm3'])-v.Volume())<.05,k
        if '-U24_neck'in k:
            g=v.Volume()*.00785;M5+=1
    b0=[float(x)for x in ref['bounds'].split()]
    assert max(abs(b[i]-b0[i])for i in range(6))<.02,k
    mass+=g/1000;hi+=g*(b[5]-300)/1e6;low+=g*(b[2]-300)/1e6
    out.append(dict(id=k,account=role,neck_g=round(g,6),z_min=round(b[2],4),z_max=round(b[5],4),release=0))
assert M5==6 and abs(tip-1219.2)<.01
save('ownership',out)
mass+=.063;hi+=.063*.65;low+=.063*.65
print('matched',len(P),'upper',mass,hi,low,tip,flush=True)
t={x['group']:x for x in rows('trade')}
dry=float(t['dry']['kg'])-float(t['head']['kg'])+mass
extra=float(t['dry']['moment_high_kgm_about_300mm'])-float(t['head']['moment_high_kgm_about_300mm'])+hi
out=[]
for n,p in [('N40',11.1),('N50',13.8),('N60',16.6)]:
    for obj in [0,.5]:
        goal=300;start=460
        total=60+dry+p+10+obj
        upper=extra+p*.16+1.5+.63*obj
        for base in [85,100,103,120]:
            deficit=upper-60*(300-base)/1000
            # Minimum permissible CG for a simple horizontal flat case. Does not allow the OEM controller, retention, support or guards.
            lowfloor=357+dict(N40=144,N50=145,N60=148)[n]/2
            row=dict(pack=n,pack_mid=start,objective_at930=obj,bare_base_z_sensitivity=base,kg=round(total,5),upper_kgm=round(upper,6),z_hi=round(300+deficit*1000/total,5),z_bare_max=round(300-upper*1000/60,5),cut_at940=round(max(0,deficit/.64),5),max_pack_z_no_cut=round(460-deficit*1000/p,4),bare_geometric_floor=lowfloor,remaining_cut_at940_if_floor=round(max(0,(deficit-p*(460-lowfloor)/1000)/.64),5),release=0)
            if base==103:print(row,flush=True)
            out.append(row)
save('budget',out)

