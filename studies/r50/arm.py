# SPDX-License-Identifier: MIT
"""Independent static screens. Python 3.11+, CadQuery 2.7. Read only frozen sibling folders."""
from pathlib import Path
import hashlib, csv, io, math, zipfile
import cadquery as cq
from functools import lru_cache
base=Path(__file__).resolve().parents[1]
g=base/'G46/studies/g46/results'
s=base/'S46/studies/s46'
def table(p):return list(csv.DictReader(p.read_text().splitlines()))
def data(n):return table(g/(n+'.csv'))
def load(n):
    occ=cq.Shape.importBrep(io.BytesIO((g/(n+'.brep')).read_bytes())).Solids()
    return dict(zip([v['id'] for v in data(n)],occ,strict=True))
def bbox(t):
    b=t.BoundingBox()
    return b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax
def near(a,b):
    return all(min(a[j+3],b[j+3])-max(a[j],b[j])>1e-6 for j in range(3))
def intersect(a,b):
    return sum(abs(v.Volume()) for v in a.intersect(b).Solids())
def geometry():
    host=(s/'results/S46-full.zip').read_bytes()
    assert host==(g.parent/'input/S46-full.zip').read_bytes()
    print('S46 host SHA256',hashlib.sha256(host).hexdigest())
    with zipfile.ZipFile(io.BytesIO(host)) as dz:
        labels=dz.read('order.txt').decode().splitlines()
        body=dict(zip(labels,cq.Shape.importBrep(io.BytesIO(dz.read('assembly.brep'))).Solids(),strict=True))
    new=load('conversion')
    keys=load('keys90')
    old={r['id'] for r in data('mass90') if float(r['kg'])<0}
    fixed={k:t for k,t in body.items() if k not in old}
    assert old<=body.keys() and len(old)==40 and len(fixed)==1995 and len(new)==44 and len(keys)==40
    d={}
    for k in old|new.keys():
        geom=new.get(k,body.get(k))
        rho=2.7e-6 if k in ('G28_U_channel','G28_R_cup','G28_R_ring','G46_face','G46_cup','G46_channel') else 7.85e-6
        d[k]=(-1 if k in old else 1)*{'G28_S_gauge':1.17,'G46_HJ2_90':1.60}.get(k,geom.Volume()*rho)
    delta=sum(d.values())
    assert abs(delta-sum(float(i['kg']) for i in data('mass90')))<1e-6
    print('Host/remove/add/alternate, kg delta, moving delta kg',len(body),len(old),len(new),len(fixed|new),round(delta,6),
          round(sum(v for k,v in d.items() if k.startswith(('G28_S_out','G46_output','G28_U_channel','G46_channel'))),6))
    box={k:bbox(t) for k,t in (fixed|new|keys).items()}
    @lru_cache(None)
    def common(k,l):return intersect((new if k in new else keys)[k],(fixed if l in fixed else new)[l])
    pairs=[(k,l) for k in new for l in fixed if near(box[k],box[l])]
    prior={(r['key'],r['other']) for r in data('synchronized') if r['label']=='shoulder'}
    print('All retained host candidates / positive intersections / additional pairs',len(pairs),
          sum(common(i,j)>1e-5 for i,j in pairs),len(set(pairs)-prior))
    assert prior<=set(pairs)
    print('Retained cap to face mm',*[round(new['G46_face'].distance(fixed[n]),5) for n in ('R9_aft_cap','R9_fore_cap')])
    print('Housing to motor radial distance mm',round(new['G46_cup'].distance(new['G46_HJ2_90']),6))
    for late in [False,True]:
        blocked={}
        for k in keys:
            hits=[]
            for l in fixed.keys()|new.keys():
                if not near(box[k],box[l]):continue
                if not late and l not in new and not l.startswith('G28_R_web'):continue
                if not late and 'output' not in k and l.startswith(('G46_output','G46_channel')):continue
                if common(k,l)>1e-5:hits.append(l)
            if hits:blocked[k]=hits
        print('Tool approach',('installed' if late else 'open supported root'),'blocked/40',len(blocked),
              sorted(set(j for v in blocked.values() for j in v)))
    outkeys=[r for r in data('bolt90') if 'output' in r['id']]
    print('Axial clearance asset check, output ends vs nominal 6 mm blind floor',
          sorted({round(box[r['id']][4]-(-311),4) for r in outkeys}), 'mm engaged')
    for y in [.49,.51]:
        # Relative lateral seating error towards +Z, retain cup and shift motor envelope.
        print('Motor radial shift, motor/cup overlap mm3',y,round(intersect(new['G46_cup'],new['G46_HJ2_90'].translate((0,0,y))),4))
if __name__=='__main__':
    geometry()

def loads():
    # Original reduced mass moments from G44 adverse 80 mm elbow (R49 hand review).
    # Local station means along each link in kg mm, 169 mm forearm skin and wrist cheeks.
    grav=9.80665
    w1,w2=2.23503501,.919416856089
    first=(201.03549618,217.14215183,76.12971859)
    # Planar inverse kinematics, lower elbow, grip 174 mm forward, y fixed.
    x=781+12.6
    wrist=x-174
    elbow=(315**2+wrist**2-305**2)/(2*wrist)
    base=first[0]*elbow/315+w1*elbow+first[1]*(wrist-elbow)/305+w2*wrist+first[2]
    delta=1.5*.1*.075*grav
    matrix={(r['task'],float(r['payload']),int(r['shoulder'])):float(r['Nm']) for r in data('matrix') if r['joint']=='S'}
    for task,p,mm in matrix:
        if mm==90:
            assert abs(matrix[task,p,80]+delta-matrix[task,p,90])<1e-7
    for p in [.25,.5]:
        force=matrix['level',p,90]
        grav_only=(base+p*x+7.5)*grav/1000
        print('kg, unfactored gravity, matrix demand, sixfold matrix, pure gravity catch mean (1.5x)',p,
              *[round(t,4) for t in (grav_only,force,6*force,9*grav_only)])
        # Uniform Ø32x83 sample extends another 23.5 mm along hand. Additional G45 tray jaws
        # 15 g at tip, and 0.444 g of forearm screw delta evaluated at 223 mm station.
        shift=.0235*p+.015*.814+.000444*(elbow+223*(wrist-elbow)/305)*.001
        revised=force+1.5*(grav+.3)*shift
        print('If same cylinder and jaw allowance at level, Nm',round(revised,4))
        if p==.5:
            print('Matrix A at assumed 52%, 40%; minimum eta for 6.1 A',
                  *[round(v,4) for v in (force/(101*.118*.52),force/(101*.118*.4),force/(101*.118*6.1))])
    for T in [matrix['level',.5,90],50,6*matrix['level',.5,90]]:
        shear=T/.031/3
        print('3 M3 active, T Nm, N each, mu at 1200 N preload, alternating shear MPa if +/-T, equivalent N',
              *[round(v,4) for v in (T,shear,shear/1200,shear/5.03,math.hypot(1200,math.sqrt(3)*shear))])
    change=data('mass90')
    firstlast=table(s/'results/electrical-totals.csv')
    before,after=firstlast
    m0=float(before['S46D_kg'])
    m=m0+sum(float(r['kg']) for r in change)
    xyz=[(float(before[k])*m0+sum(float(r[k])*float(r['kg']) for r in change))/m for k in 'xyz']
    print('S46 electrical alternative 90 mm sensitivity, kg & xyz mm',round(m,6),*[round(d,5) for d in xyz])
    print('Absolute residual mm vs S46',*[round(abs(d-float(after[k])),6) for d,k in zip(xyz,'xyz')])
if __name__=='__main__':
    loads()
