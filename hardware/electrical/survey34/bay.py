"""SPARK-1 | MIT. Inert gauge model. No manufacturing release."""
import argparse
import csv
import hashlib
import io
import zipfile
from pathlib import Path
import cadquery as cq

ROOT=Path(__file__).resolve().parents[3]
Z=(0,0,1)
cq.Shape._bool_op.__defaults__=(False,)


def box(x,X,y,Y,z,T):
    return cq.Solid.makeBox(X-x,Y-y,T-z,(x,y,z))


def rod(x,y,z,T,r):
    return cq.Solid.makeCylinder(r,T-z,(x,y,z),Z)


def bounds(q):
    b=q.BoundingBox()
    return (b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax)


def sep(a,b):
    return max(max(a[i]-b[i+3],b[i]-a[i+3]) for i in range(3))


def hashed(file,expect):
    assert hashlib.sha256(file.read_bytes()).hexdigest()==expect,file


def fetch(folder,arch,key):
    with (folder/'parts.csv').open() as f:
        rows=list(csv.DictReader(f))
    with zipfile.ZipFile(folder/arch) as f:
        solids=cq.Shape.importBrep(io.BytesIO(f.read(key))).Solids()
    pairs={}
    for r,q in zip(rows,solids,strict=True):
        assert max(abs(a-b) for a,b in zip(bounds(q),map(float,r['bounds_mm'].split())))<.001
        pairs[r['id']]=q
    assert len(pairs)==len(rows)
    return pairs,rows


def inputs(s33):
    cad=ROOT/'cad'
    hashed(cad/'parts.csv','a953e1f41f9327ae8f9dc97c0417ffbbfe2c22795593163bc8547ecd3f5d9a50')
    hashed(cad/'assembly.zip','ea5aa8b956abfd7414cc8233b25ba882d7dbc81c5b91636df28d951291dd7ccc')
    hashed(s33/'parts.csv','3c28ba314d1afddc3d2e7e8c4e0564d4002618f3ec522b16bf25b08a4589e7e2')
    hashed(s33/'Frame.zip','7a97346eeb1e2eb3e9ab9de279bc75ae19d8efa6a1f16b696847984e5729b3d3')
    base,rb=fetch(cad,'assembly.zip','assembly.brep')
    aux,ra=fetch(s33,'Frame.zip','Frame.brep')
    assert len(base)==2033 and len(aux)==79
    excluded={r['id'] for r in rb if r['module']=='03-battery'}
    for k in base:
        if k.startswith(('K29_','G30_')) or (k.startswith('C30_') and not k.startswith('C30_receiver_')):
            excluded.add(k)
        if k.startswith('G25_') and ('_M8_' in k or k.endswith('_cartridge')):
            excluded.add(k)
        if 'trim_'+k in aux:
            excluded.add(k)
    ref={k:q for k,q in base.items() if k not in excluded}
    ref.update({k:q for k,q in aux.items() if k.startswith(('portal_','tiebolt_','trim_','fork','pod','disc_','stem','wheelbolt_'))})
    assert len(ref)==1970,len(ref)
    return ref,aux,ra


def design(ref):
    parts={}
    tags={}
    def add(k,q,desc,rho,phase):
        solid=q.clean().Solids()
        assert len(solid)==1 and solid[0].isValid(),k
        parts[k]=solid[0]
        tags[k]=(desc,rho,phase)
    def symmetric(s,a,b):
        return sorted((s*a,s*b))
    # Match existing S33 seat at X +/-68, Y +/-115, Z200. Drop the span.
    for i in (-1,1):
        xlo,xhi=symmetric(i,30,82)
        q=box(xlo,xhi,-115,115,145,160)
        for s in (-1,1):
            q=q.fuse(box(xlo,xhi,*symmetric(s,92,115),159,208))
            q=q.fuse(cq.Solid.makeCylinder(7,7,(68*i,114*s,200),(0,s,0)))
            q=q.cut(cq.Solid.makeCylinder(4,31,(68*i,91*s,200),(0,s,0)))
            q=q.cut(rod(40*i,101*s,188,210,3),rod(62*i,55*s,146,161,2.5))
        add(f'lowtie_{i}',q,'Machined tie 7075-T651 gauge',2.81,1)
    # Thin return walls are idealized. Bend, seam and corner allowances unresolved.
    pan=box(-119.5,149.5,-89,89,160,181).cut(box(-117,147,-86.5,86.5,163,183))
    for x in (-62,62):
        for y in (-55,55):
            head=cq.Solid.makeCone(2.5,5,2.5,(x,y,160.5),Z)
            shank=rod(x,y,148,160.5,2.5)
            pan=pan.cut(rod(x,y,159,164,2.8),cq.Solid.makeCone(2.5,5.3,2.8,(x,y,160.3),Z))
            add(f'bedbolt_{x}_{y}',head.fuse(shank).cut(rod(x,y,161,164,1.6)),'M5 flush seat gauge',7.85,2)
    add('pan',pan,'Aluminum seat concept',2.7,2)
    # 261 x 169 x 212 is a rounded upright reservation, no inferred terminal drawing.
    cell=box(-115.5,145.5,-84.5,84.5,165,377)
    mat=box(-117,147,-86.5,86.5,163,179).cut(box(-115.5,145.5,-84.5,84.5,165,180))
    add('liner',mat,'Dielectric fitted liner proxy',1.2,2)
    add('LT60',cell,'LiTime 25.6 V 60 Ah reservation',12.202e6/cell.Volume(),3)
    for i in (-1,1):
        x=40*i
        bar=box(x-9,x+9,-110,110,380,388)
        for s in (-1,1):
            y=101*s
            bar=bar.cut(rod(x,y,379,389,3.4))
            add(f'stud_{i}_{s}',rod(x,y,192,398,3),'M6 stud length gauge',7.85,4)
            ring=rod(x,y,388,390,7.5).cut(rod(x,y,387,391,3.2))
            add(f'washer_{i}_{s}',ring,'M6 flat seat gauge',7.85,5)
            nut=rod(x,y,390,396,5.85).cut(rod(x,y,389,397,3))
            add(f'nut_{i}_{s}',nut,'M6 locking nut gauge',7.85,5)
        add(f'bar_{i}',bar,'Aluminum retention bar',2.7,5)
        add(f'pad_{i}',box(x-9,x+9,-79,79,377,380),'Dielectric pressure pad proxy',1.2,4)
    # Terrain exclusion is a protected volume, not a part. Explicitly expose the lost reserve.
    add('floor_keep',ref['D24_exclusion'].intersect(box(-120,120,-125,125,0,140)),'Revised lower exclusion ONLY',0,0)
    for k in ['rib-00','rib-01']:
        for side in (-1,1):
            c=ref[k].intersect(box(-98,98,*symmetric(side,88,116),207,229))
            add(k+'_'+str(side),c,'Dedicated end seat study only',2.7,1)
    for j in (0,1):
        k='S9_cap'+str(j)
        c=ref[k].cut(box(110,153,-92,92,165,200))
        add(k,c,'Clearance return revision',1.22,7)
    leaf=ref['T8_L1_leaf']
    middle=box(133,164,-89,89,200,404)
    c=leaf.cut(middle).fuse(leaf.intersect(middle).translate((6,0,0)))
    for s in (-1,1):
        c=c.fuse(box(146.6,157.8,*symmetric(s,87.8,90.2),202,403))
    add('T8_L1_leaf',c,'Local center rise 6 mm',1.22,7)
    return parts,tags


def write(folder,k,header,rows):
    with (folder/(k+'.csv')).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header.split()+['release'])
        for row in rows:
            assert len(row)==len(header.split())
            w.writerow([round(float(x),7) if isinstance(x,float) else x for x in row]+[0])


def overview(folder,s33):
    ref,aux,ra=inputs(s33)
    proposed,tags=design(ref)
    revised=['D24_exclusion','rib-00','rib-01','T8_L1_leaf','S9_cap0','S9_cap1']
    fixed={k:q for k,q in ref.items() if k not in revised}
    full=fixed|proposed
    limit={k:bounds(q) for k,q in full.items()}
    bodies=[]
    for k,q in proposed.items():
        desc,rho,seq=tags[k]
        bodies.append((k,seq,desc,rho,q.Volume()*rho/1e6,*q.Center().toTuple(),*bounds(q)))
    write(folder,'parts','id stage study density_g_cc kg cx cy cz xmin ymin zmin xmax ymax zmax',bodies)
    print('proxies',len(bodies),'gross kg',sum(r[4] for r in bodies),flush=True)
    pairs=[]
    checks=[]
    def check(label,obj,environment,skip=()):
        b=bounds(obj)
        compared=near=hits=contacts=0
        gap=6.
        for k,q in environment.items():
            if k in skip:
                continue
            compared+=1
            ext=limit[k]
            if sep(b,ext)>6.0001:
                continue
            near+=1
            overlap=sum(abs(z.Volume()) for z in obj.intersect(q).Solids()) if sep(b,ext)<-.000001 else 0.
            dist=0. if overlap>.0001 else obj.distance(q)
            hits+=int(overlap>.0001)
            contacts+=int(dist<=.00001 and overlap<=.0001)
            pairs.append((label,k,dist,overlap))
            gap=min(gap,dist)
            if overlap>.0001 and label in proposed:
                print('INTERFERENCE',label,k,round(overlap,3),flush=True)
        checks.append((label,compared,near,hits,contacts,gap))
    for j,(k,q) in enumerate(proposed.items()):
        check(k,q,full,list(proposed)[:j+1])
    # Every installed body outside replaced set remains. Nominal face contacts are reported.
    omit={'floor_keep','S9_cap0','S9_cap1','T8_L1_leaf'}
    obstacles={k:v for k,v in full.items() if k in fixed or k in omit or k.startswith('rib')}
    for p in (0,1,2,3):
        check(f'case_external_{p}',box(-115.5-p,145.5+p,-84.5-p,84.5+p,165-p,377+p),obstacles)
    check('terminal_reserve',box(-115.5,145.5,-84.5,84.5,377,402),full,{'LT60'})
    check('installed_lift',box(-115.5,145.5,-84.5,84.5,165,427),obstacles)
    # Bare chassis during supported bench assembly. No other parts may be removed ad hoc.
    stage={k:q for k,q in full.items() if (k in proposed and tags[k][2]<=2) or
           k.startswith(('portal_','tiebolt','pod','fork','disc_','wheelbolt','G25_'))}
    check('top_insert',box(-115.5,145.5,-84.5,84.5,165,825),stage)
    check('fixture_lateral',box(-126,156,-90,90,185,833),stage)
    check('fixture_end_only',box(-126,156,-85.8,85.8,182,825),stage)
    # Alternative packs are generic space claims, replacing the entire LiTime module.
    study={k:q for k,q in obstacles.items() if k not in ('T8_L1_leaf','S9_cap0','S9_cap1')}
    for y,z in [(54,228),(60,234)]:
        check('rex_withdraw_'+str(y),box(-108,450,-y,y,166,166+z),study)
    # Same three removable skin gauges. Sweep the full union of rectilinear poses.
    for z in (178,182,186):
        for p in (0,2,4):
            check(f'rex_raised_{z}_{p}',box(-108-p,450,-54-p,54+p,z-p,z+228+p),study)
        check(f'rex_case_{z}',box(-108,132,-54,54,z,z+228),obstacles)
        check(f'rex_case_plus_receiver_{z}',box(-126,142,-60,60,z-10,z+234),obstacles)
    check('rex_closed',box(-108,132,-54,54,166,394),obstacles)
    check('A30AL_case',box(-119,150.24,-93.98,93.98,245,377.08),obstacles)
    check('A30AL_exit',box(-119,450,-93.98,93.98,245,377.08),study)
    check('SWIB2440',box(-80,80,-90,90,166,596),obstacles)
    check('SWIB2420',box(-80,80,-90,90,166,448),obstacles)
    check('G812554',box(-105,267.11,-98.55,98.55,166,285.89),obstacles)
    for i in (-1,1):
        for j in (-1,1):
            check(f'hex_{i}_{j}',rod(i*62,j*55,163,905,6),stage,{'liner'})
            for early in (0,1):
                eligible={k:q for k,q in full.items() if k in stage or k in proposed} if early else full
                check(f'nut_tool_{i}_{j}_early{early}',rod(i*40,j*101,390,500,9.5),eligible,
                      {f'stud_{i}_{j}',f'nut_{i}_{j}'})
    write(folder,'clearance','item comparisons near overlaps contacts gap_capped_6_mm',checks)
    write(folder,'pairs','item other distance_mm overlap_mm3',pairs)
    delta=[]
    for r in ra:
        if r['id'] not in fixed:
            delta.append((r['id'],'replaceS33',-float(r['kg'])))
    for k in revised:
        rho=2.7 if 'rib' in k else 0 if k=='D24_exclusion' else 1.22
        delta.append((k,'replaceS30',-rho*ref[k].Volume()/1e6))
    for row in bodies:
        delta.append((row[0],'propose',row[4]))
    write(folder,'substitution','id treatment kg',delta)
    print(len(checks),'checks',len(pairs),'near pairs, net substitution kg',sum(t[2] for t in delta))
    group=cq.Compound.makeCompound(list(proposed.values()))
    buf=io.BytesIO()
    group.exportBrep(buf)
    member=zipfile.ZipInfo('review.brep',(2026,12,25,0,0,0))
    with zipfile.ZipFile(folder/'review.zip','w') as z:
        z.writestr(member,buf.getvalue(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    assert len(cq.Shape.importBrep(io.BytesIO(buf.getvalue())).Solids())==len(proposed)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    p=argparse.ArgumentParser()
    p.add_argument('s33',type=Path)
    p.add_argument('out',type=Path)
    args=p.parse_args()
    out=args.out.resolve()
    assert not out.is_relative_to(ROOT)
    out.mkdir(parents=True,exist_ok=False)
    overview(out,args.s33)
