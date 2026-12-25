"""G37 X2 isolated harness interface and S36 aperture budget. No material alteration."""
import sys,csv,math,hashlib,zipfile,io
from pathlib import Path
import cadquery as cq
src,out=map(Path,sys.argv[1:])
assert __debug__
out.mkdir(exist_ok=False)
def save(path,names,rows):
    with (out/(path+'.csv')).open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(names.split()+['release'])
        for r in rows:w.writerow(list(r)+[0])
def pin(n,d):
    assert hashlib.sha256((src/n).read_bytes()).hexdigest()==d
pin('benchX.csv','8503eefaf1aba9dbf1cc9215336ca770eda15be9c065e1025feab7534371505c')
pin('benchX.zip','2a988fd82d64f9be3623190c83425232db3b35c42157617eb46ae0e3edada74d')
rows=list(csv.DictReader((src/'benchX.csv').open()))
with zipfile.ZipFile(src/'benchX.zip') as z:
    parts=dict(zip([r['id'] for r in rows],cq.Shape.importBrep(io.BytesIO(z.read('dock.brep'))).Solids(),strict=True))
assert len(parts)==49
cq.Shape._bool_op.__defaults__=(False,)
def box(x,y,z,l,w,h):
    return cq.Solid.makeBox(l,w,h,(x,y,z))
def clash(p,q):
    return sum(abs(s.Volume()) for s in p.intersect(q).Solids())
old=parts['lid']

pin('portsX2.csv','df5e6b3fdb2607fb56db02ef4a3fafa4588e06c3dbe5d96dee9fce1bcd2f4a3f')
pin('portsX2.zip','0f60fe5720cb8702afaee4fe36eecf569895aee163273c35aad37d1cbc0a2b6f')
rows=list(csv.DictReader((src/'portsX2.csv').open()))
with zipfile.ZipFile(src/'portsX2.zip') as z:
    x2=dict(zip([r['id'] for r in rows],cq.Shape.importBrep(io.BytesIO(z.read('docked.brep'))).Solids(),strict=True))
assert len(x2)==67
checks=[]
for y,side in [(-41,'R'),(41,'L')]:
    # PP45 pair and assumed keyed guards through lid BEFORE split bushing placement.
    for label,depth,width in [('bare_PP',8.4,16.8),('keyed',18,26),('keyed_large',24,34)]:
        for dx in [0,2,3.1]:
            sweep=box(90+dx-depth/2,y-width/2,337.74,depth,width,80)
            checks.append([label,side,dx,round(clash(old,sweep),5),round(clash(x2['lid'],sweep),5),
                           round(x2['lid'].distance(sweep),5)])
save('pass','gauge side dx_mm X_lid_mm3 X2_lid_mm3 X2_gap_mm',checks)
# Factory boot and key size are unknown. Sweep tangent heights over the same route.
bend=[]
for y,side in [(-41,'R'),(41,'L')]:
    for R in [26,36,46]:
        for offset in (0,.1,.25):
            # OD10 bundle is a gauge. Two tangent round cables within that
            # circle must each be no larger than OD5 including insulation.
            c=(90+R,y+offset,353)
            arc=cq.Solid.makeTorus(R,5,c,(0,1,0)).intersect(box(80,y-10,353,R+10,20,R+10))
            stem=cq.Solid.makeCylinder(5,15.26,(90,y+offset,337.74))
            tail=cq.Solid.makeCylinder(5,20,(90+R,y+offset,353+R),(1,0,0))
            gauge=stem.fuse(arc,tail).clean()
            assert gauge.isValid()
            cap=box(110+R,y+offset-13,353+R-9,55,26,18)
            seen={}
            clearance=min(gauge.distance(x2['seal_'+side+'_'+tag]) for tag in ('outer','inner'))
            for k,q in x2.items():
                if k.startswith(('plug_','cable_')) or q.BoundingBox().zmax<=337.74001: continue
                vol=clash(q,gauge)+clash(q,cap)
                if vol>1e-5:seen[k]=vol
            bend.append([side,R,offset,round(clearance,5),round(sum(seen.values()),5),'|'.join(seen) or 'clear',
                         round(402-(353+R+9),3),round(255-(165+R),3),round(35.26+math.pi*R/2,3)])
save('portX2','side centerline_R_mm error_y_mm seal_gap_mm interference_mm3 hits vertical_margin_mm forward_margin_mm path_to_plug_mm',bend)
# Straight and bend depth budget. Fixed hood central flat section only. Two near
# orthogonal exits from the SB50 ends. Holder length, bend radius and OD unconfirmed.
budget=[]
for straight in (5,10,15):
    for R in (15,20,25,35):
        extent=81.3/2+straight+R+4
        budget.append([straight,R,4,round(extent,2),round(69.4-extent,2),round(57.5-extent,2)])
save('bend','straight_mm centerline_R_mm jacket_radius_mm required_halfwidth_mm hood_gap_mm reserve_gap_mm',budget)
