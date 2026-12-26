"""R47 digital comparison and editable relief on the early split cowl. Millimeters. No release."""
import hashlib,zipfile,io,csv
from pathlib import Path
import cadquery as cq
cq.Shape._bool_op.__defaults__=(False,)
def source(name,digest):
    b=(Path('inputs')/('SPARK-1-'+name+'-review.zip')).read_bytes()
    assert hashlib.sha256(b).hexdigest()==digest
    return zipfile.ZipFile(io.BytesIO(b))
def csvrows(b):return list(csv.DictReader(io.StringIO(b.decode('utf8'))))
def parts(b):
    z=zipfile.ZipFile(io.BytesIO(b))
    return dict(zip(z.read('order.txt').decode().splitlines(),cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids(),strict=True))
def dims(s):
    a=s.BoundingBox()
    return (a.xmin,a.ymin,a.zmin,a.xmax,a.ymax,a.zmax)
def broad(a,b):
    return all(a[j]<b[j+3]-.00001 and b[j]<a[j+3]-.00001 for j in range(3))
def vol(a,b):return sum(abs(v.Volume()) for v in a.intersect(b).Solids())
def box(x,y,z,X,Y,Z):return cq.Solid.makeBox(X-x,Y-y,Z-z,(x,y,z))
def xhole(x,y,z,r,d):return cq.Solid.makeCylinder(r,d,(x,y,z),(1,0,0))
def stylecheck():
    a=source('S43','94911cacd9a7b1d2027795a913846b2deddafdb30c5b169dba3c88804083cc8f')
    p='studies/s43/results/'
    g=parts(a.read(p+'paired-body.zip'))
    r={w['id']:w for w in csvrows(a.read(p+'paired-index.csv'))}
    v={w['id']:w for w in csvrows(a.read(p+'view.csv'))}
    assert g.keys()==r.keys()==v.keys() and len(g)==1977
    print('S43 CAD / palette / inventory match',len(g),'shield skipped', [k for k in v if v[k]['shield']=='1'])
    keep=['D14_','G25_L_back_sweep','G25_L_front_sweep','G25_R_back_sweep','G25_R_front_sweep','G25_R_tire','G25_L_tire','V25_','N9_fixed','W9_','TR_pan','TR_hatch','S25_line','G28_F_yoke','T8_L1_leaf','H9_GL_guard_PC','H9_GV_opal','H9_S04_visor','H9_Flexible_antenna','H9_IR_cheek_bar','R5_panel','R9_fore_cap','R9_aft_cap','G23_palm']
    with open('exterior.csv','w',newline='')as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('id rgb display dx_mm dy_mm dz_mm x_min y_min z_min x_max y_max z_max release'.split())
        for k,s in g.items():
            if not k.split('-',1)[1].startswith(tuple(keep)):continue
            b=dims(s)
            assert max(abs(x-y)for x,y in zip(b,map(float,r[k]['bounds'].split())))<.01,k
            d=[b[j+3]-b[j]for j in range(3)]
            label='transparent.omitted'if v[k]['shield']=='1'else 'travel.gauge'if k.endswith('sweep') and 'G25' in k else 'model'
            w.writerow([k,v[k]['rgb'],label]+[round(n,4)for n in d+list(b)]+[0])
    for k in v:
        if 'D14' in k:print(k,v[k]['rgb'])
    print('Physical shell in this model includes TR_pan, line, V25, R9, N9. A mesh edge or pixel color is not a machined detail.')
# Early co-ordination input only. Reference S44 model.py 51db310fee4950e14e7a28eb528dfe41319a59661fae38d412ec646ef424ce40.
# Use the same surface datums, split and nominal 2.4 wall. No through-vent or separate trim.
def early():
    def cup(x,y,z,X,Y,Z,r):
        s=box(x,y,z,X,Y,Z)
        return s.fillet(r,[e for e in s.Edges() if abs(e.Center().x-X)<.001])
    outside=cup(145,-110,203,269,110,403,22)
    inside=cup(144,-107.6,205.4,266.6,107.6,400.6,19.6)
    return outside.cut(inside).cut(box(140,-103,399,211,103,420))
def decorate(h,s,height=.8):
    """h is an individual pre-drilled half mounted in world coordinates. Returns one solid."""
    positive=s>0
    # Slanted orange field at bottom, dark raised sill and three dark horizontal or two vertical ribs.
    g=1.5
    flash=[(g,251),(36,251),(48,284),(g,284)] if positive else [(-48,251),(-g,251),(-g,284),(-36,284)]
    def pad(contour,r=1.8):
        return cq.Workplane('YZ',origin=(268.9,0,0)).polyline(contour).close().extrude(height+.1).edges('|X').fillet(r).val()
    def rect(a,b,c,d,r):
        return pad([(a,b),(c,b),(c,d),(a,d)],r)
    regions=[pad(flash),rect(g if positive else -26,233,26 if positive else -g,247,3)]
    if positive:regions.extend(rect(4,z,53,z+9,3)for z in (311,327,343))
    else:regions.extend(rect(y,311,y+10,352,3) for y in (-30,-13))
    return h.fuse(*regions).clean(),regions
def check():
    g=parts(source('L21','de12d34503d707fd67f1c2b77ffb9f5451e877656cee6fb5276d8765be5d2e86').read('integration.zip'))
    bounds={k:dims(v)for k,v in g.items()}
    print('L21 external comparison',len(g),'with early split cowl datum in place of T8 leaf, no other draft S44 metal requalified')
    tools=[xhole(269,s*65,z,8,150) for s in [-1,1] for z in [259,374]]
    datum=early();partsout=[];add=0
    for s in [-1,1]:
        a,b=sorted([s*.5,s*111])
        raw=datum.intersect(box(144,a,202,270,b,404))
        for z in [259,374]:raw=raw.cut(xhole(265,65*s,z,2.4,10))
        assert abs(raw.Volume()-147946.3378)<.001
        v,relief=decorate(raw,s)
        assert len(v.Solids())==1 and v.isValid()
        d=dims(v)
        print('Half',s,'raw mm3',round(raw.Volume(),4),'delta g @1.27',round((v.Volume()-raw.Volume())*.00127,4),'extents',*(round(d[j+3]-d[j],2)for j in range(3)))
        add+=(v.Volume()-raw.Volume())*.00127
        print('Tool clearance new relief only, mm min',round(min(t.distance(q) for q in relief for t in tools),3))
        print('Hits on forward (+X) swept rectangular lead space, relief only')
        for j,q in enumerate(relief):
            x,y,z,X,Y,Z=dims(q)
            e=box(269,y,z,X+250,Y,Z)
            hits=[k for k,d in bounds.items() if broad(d,dims(e)) and vol(e,g[k])>.00001]
            assert not hits,hits
            print(s,j,('orange'if j==0 else 'navy'),'clear')
        partsout.append(v)
    print('Total added g',round(add,4),'seam minimum',round(partsout[0].distance(partsout[1]),3))
    cq.Compound.makeCompound(partsout).exportStep('r47-cowl-study.step')
    rr=cq.importers.importStep('r47-cowl-study.step').val().Solids()
    assert len(rr)==2 and all(k.isValid()for k in rr)
    assert abs(sum(k.Volume()for k in rr)-sum(k.Volume()for k in partsout))<.002
    print('Two solids reimported, no approval of cowl, complete removal, tools, support, printing, heat, use or manufacture.')
if __name__=='__main__':stylecheck();check()

