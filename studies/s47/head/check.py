# SPDX-License-Identifier: MIT
"""SPARK-1 S47, stationary inspection doors. Run with G47 results and L25 as arguments.
Third argument is an optional output directory. No fixture in the installed delta.
"""
import csv,math,io,sys,hashlib,zipfile
from pathlib import Path
from itertools import product
from multiprocessing import get_context
import cadquery as cq
cq.Shape._bool_op.__defaults__=(False,)
g,l=map(Path,sys.argv[1:3]); out=Path(sys.argv[3]) if len(sys.argv)>3 else Path(__file__).parent
out.mkdir(exist_ok=True,parents=True)
def rd(path):return list(csv.DictReader(path.read_text(encoding='utf-8-sig').splitlines()))
def write(name,fields,data):
    with (out/(name+'.csv')).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(fields.split()+['release']);w.writerows([*row,0] for row in data)
def read(path):
    with zipfile.ZipFile(path) as z:
        return dict(zip(z.read('order.txt').decode().splitlines(),cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids(),strict=True))
def box(q):
    b=q.BoundingBox();return b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax
def near(a,b):return all(min(a[i+3],b[i+3])-max(a[i],b[i])>1e-6 for i in range(3))
def vol(q):return sum(abs(s.Volume()) for s in q.Solids())
def along(x,end,y,z,r):return cq.Solid.makeCylinder(r,end-x,(x,y,z),(1,0,0))
def rz(q,a):return q.rotate((0,0,0),(0,0,1),a)
def compound(D):return cq.Compound.makeCompound(list(D.values()))
def direction(i):return [(1,1),(-1,1),(-1,-1),(1,-1)][i]
def driver(x,y,z,r,L,a):
    return rz(along(x,x+33,y,z,r).fuse(along(x+33,x+L,y,z,3.1),along(x+L,x+L+72,y,z,12)),a)
def inspect(stage,q,pool,key,x=0,y=0,z=0,angle=0):
    b=box(q);n=0;hits=[]
    for name,obstacle in pool.items():
        if not near(b,bounds[name]): continue
        n+=1;iv=vol(obstacle.intersect(q))
        if iv>1e-5: hits.append(name+' '+format(iv,'.6f'))
    return [stage,key,x,y,z,angle,len(pool),n,len(hits),' | '.join(hits)]
def unit(i):
    prefix=f'L{i}_';u,v=direction(i);base=math.degrees(math.atan2(v*111,u*76))
    shoes={k:h for k,h in pick.items() if k.startswith(prefix)}
    test=final|shoes
    exam=[]
    for j in (0,1):
        deg=(12,34)[j];a=math.degrees(math.atan2(v*math.sin(math.radians(deg)),u*math.cos(math.radians(deg))))
        part=prefix+str(j)+'_'
        for dist in (0,.1,.5,1,2,4,8,12,18,24,36,48):
            tool=rz(shoes[part+'shoe'],-a).translate((dist,0,0))
            pool={k:q for k,q in test.items() if not k.startswith((part+'shoe',part+'service'))}
            exam.append(inspect('shoe_radial',rz(tool,a),pool,part+'shoe',dist))
        for s in (-1,1):
            label=part+'service'+str(s)
            other={k:q for k,q in test.items() if k!=label}
            exam.append(inspect('driver',driver(158,s*4.85,923.65,3.85,120,a),other,label))
            if j==1:continue
            idx=(s+1)//2;label=f'L{i}_M4x16_{idx}'
            other={k:q for k,q in test.items() if k!=label}
            exam.append(inspect('driver',driver(146.1,s*6,923.8,3.8,169,base),other,label))
            # A maximum head alone and a hypothetical full-size straight 0.5 mm runout.
            end=rz(along(146.1,150.1,s*6,923.8,3.61),base)
            exam.append(inspect('max_head',end,other,label))
            tip=rz(along(145.6,146.1,s*6,923.8,2.35),base)
            exam.append(inspect('runout_challenge',tip,other,label))
            # Screw shank sweep volume = initial shank and head swept outward 25mm.
            sweep=rz(along(130.1,146.1,s*6,923.8,2).fuse(along(146.1,175.1,s*6,923.8,3.61)),base)
            exam.append(inspect('fastener_sweep',sweep,other,label))
            tube=f'L{i}_bushing{idx}'
            other.pop(tube)
            shoulder=rz(along(math.hypot(76,111)+6,145.1,s*6,923.8,3.2).fuse(along(145.1,171.1,s*6,923.8,4.6)),base)
            exam.append(inspect('sleeve_sweep',shoulder,other,tube))
    panel=compound({k:q for k,q in test.items() if k.startswith(prefix) and not any(t in k for t in ('_pad','_M4x16','_bushing'))})
    pool={k:q for k,q in test.items() if not k.startswith(prefix)}
    for d in (0,.05,.15,.35,.5,1,1.5,2,3,4,5,6,8,10,14,18,22,26,32,40,48,60,72,86,100,125,155,180,210,250,300,355,390):
        exam.append(inspect('egress',panel.translate((u*d,0,0)),pool,prefix,u*d))
    for label,w,h,t,travel in [('near',.45,.45,.12,[0,.25,.5,1,1.5]),('nominal_guide',.10,.10,.12,[0,.25,1,2]),('offset',1.25,1.5,.20,[2,40])]:
        for left,up in product([-1,1],repeat=2):
            o=(u*76,v*111,923.8)
            q=panel.rotate(o,(o[0]+1,o[1],o[2]),t*up).rotate(o,(o[0],o[1],o[2]+1),t*left)
            for d in travel:
                disp=(u*d,left*w,up*h)
                exam.append(inspect(label,q.translate(disp),pool,prefix,*disp,t))
    print('quadrant',i,len(exam),flush=True)
    return exam
if __name__=='__main__':
    pins=[g/'parked.csv',g/'parked.brep',l/'panels.zip',l/'pickup.zip',l/'panel-mass.csv',l/'S46-joined-ids.csv',l/'capture-mass.csv']
    write('inputs','name sha256',[(p.name,hashlib.sha256(p.read_bytes()).hexdigest()) for p in pins])
    rows=rd(g/'parked.csv')
    original=dict(zip([r['id']for r in rows],cq.Shape.importBrep(str(g/'parked.brep')).Solids(),strict=True))
    assert len(original)==2138
    panels=read(l/'panels.zip');pick=read(l/'pickup.zip')
    assert len(panels)==48 and len(pick)==24 and not (set(panels)|set(pick))&set(original)
    assert all(q.isValid() for q in panels.values())
    head={r['cad_id']:r for r in rd(l/'S46-joined-ids.csv') if r['module']in('L24','G46 collar')}
    assert len(head)==702 and head.keys()<=original.keys() and not {r['id'] for r in rd(l/'capture-mass.csv')} & original.keys()
    old={k for k in head if k.startswith(('Q0_','Q1_','Q2_','Q3_')) or k.startswith('J24_M4_') and k[-1] in '23'}
    assert len(old)==36 and {'K24_SL09_hub','TBM2G09413A','K24_SL09_body'}<=head.keys()-old
    base={k:q for k,q in original.items() if k not in old}
    final=base|panels;assert len(final)==2150
    bounds={k:box(q) for k,q in (original|panels|pick).items()}
    assert all(math.dist(bounds[r['id']],list(map(float,r['bounds'].split())))<.001 for r in rows)
    assert abs(max(b[5]for b in bounds.values())-1219.2)<.001
    selected={r['id']:r for r in rd(l/'panel-mass.csv') if r['fixture']=='0'}
    assert selected.keys()==panels.keys()
    delta=[('remove',k,-float(r['kg']),*[float(r[c]) for c in 'xyz']) for k,r in head.items() if k in old]
    for k,q in panels.items():
        r=selected[k]
        kg=q.Volume()*{'steel':7.85,'PETG':1.27,'Al':2.70,'foam':.352*1.59/1.2}[r['material']]*1e-6
        assert abs(kg-float(r['g'])*1e-3)<1e-7
        delta.append(('insert',k,kg,*q.Center().toTuple()))
    write('delta','action id kg x_mm y_mm z_mm',delta)
    print('Added kg',sum(row[2] for row in delta),'total kg',sum(row[2] for row in delta)+sum(float(r['kg']) for r in head.values()),flush=True)
    # Keep original byte streams in standard S47 overlay order.
    with zipfile.ZipFile(l/'panels.zip')as src,zipfile.ZipFile(out/'stationary.zip','w')as z:
        for name in ('order.txt','assembly.brep'):
            z.writestr(zipfile.ZipInfo(name),src.read(name),compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    checks=[]
    candidates=dict(base)
    for key,q in panels.items():
        checks.append(inspect('parked',q,candidates,key))
        candidates[key]=q
    print('static',sum(row[8] for row in checks),flush=True)
    with get_context('fork').Pool(3) as workers:
        for cases in workers.map(unit,range(4)):checks.extend(cases)
    write('checks','stage id travel_mm dy_mm dz_mm tilt_deg pool near clashes obstruction_and_mm3',checks)
    report=[]
    for key in dict.fromkeys(r[0]for r in checks):
        sel=[r for r in checks if r[0]==key]
        report.append((key,len(sel),sum(r[7]for r in sel),sum(bool(r[8])for r in sel)))
    write('summary','stage cases close_checks obstructed_cases',report)
    print(report)
