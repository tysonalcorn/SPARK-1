"""Offline, independent challenge cases for three alternative digital studies."""
import argparse
from hashlib import sha256
from math import atan2, cos, radians, sin, sqrt
import numpy as np
import cadquery as cq
import csv,io,zipfile
from pathlib import Path
from math import hypot
from collections import Counter
from itertools import product
cq.Shape._bool_op.__defaults__=(False,)

def read_brep(path):
    with zipfile.ZipFile(path) as z:
        key, = [n for n in z.namelist() if n.endswith('.brep')]
        return cq.Shape.importBrep(io.BytesIO(z.read(key))).Solids()

def rows(path):
    with open(path,encoding="utf8",newline="") as f:
        return list(csv.DictReader(f))

def bbox(s):
    b=s.BoundingBox()
    return (b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax)

def overlap(a,b):
    return sum(abs(p.Volume()) for p in a.intersect(b).Solids())

def near(u,v,gap=0):
    return all(u[i] <= v[i+3]+gap and u[i+3]>=v[i]-gap for i in range(3))

def main_model(root):
    q=read_brep(root/'cad/assembly.zip')
    tbl=rows(root/'cad/parts.csv')
    return dict(zip((r['id'] for r in tbl),q,strict=True))

def pin(file, reference):
    assert sha256(file.read_bytes()).hexdigest() == reference, file


def tagged(path,tag):
    with zipfile.ZipFile(path) as z:
        names=z.read(tag+'.txt').decode().splitlines()
        solids=cq.Shape.importBrep(io.BytesIO(z.read(tag+'.brep'))).Solids()
        assert len(names) == len(set(names))
        return dict(zip(names,solids,strict=True))


def head(d,base,register):
    src=d/'native/C7B.zip'
    pin(src, '54aa30e19a6a482e8130e9a4d947024d43d628b8a648c4d77877c128c44a7867')
    keeper=d/'service/T8.zip'
    pin(keeper,'8d6e50030fc3a345f59bc96ddb217335e014275880cd2c1920e2b922c596ba77')
    new=tagged(src,'installed')
    keep={r['id']:base[r['id']] for r in register if r['revision']!='L3'}
    assert len(keep)==1257 and len(new)==801 and not keep.keys()&new.keys()
    parts=rows(d/'native/members.csv')
    assert [r['id'] for r in parts]==list(new)
    masses={r['id']:float(r['gram']) for r in parts}
    bom=rows(d/'bom/C7B-installed.csv')
    ids=Counter(v for r in bom for v in r['cad_ids'].split('|') if v)
    assert ids == Counter(new.keys())
    for r in bom:
        assert abs(sum(masses[k] for k in r['cad_ids'].split('|') if k)-float(r['cad_g']))<.0001
    print('L8 retained/head/installed',len(keep),len(new),len(new)+len(keep))
    print('BOM rows / head mass g / P group g',len(bom),round(sum(masses.values()),5),
          round(sum(masses[r['id']] for r in parts if r['frame']=='P'),5))
    # Independent broad phase with exact common volume for all head-to-retained pairs.
    names=list(keep)
    b=np.array([bbox(x) for x in keep.values()])
    checked=0
    hit=0
    for key,val in new.items():
        a=bbox(val)
        mask=(b[:,3:]>=np.array(a[:3])-1e-5)&(b[:,:3]<=np.array(a[3:])+1e-5)
        for j in np.nonzero(mask.all(axis=1))[0]:
            checked+=1
            hit+=int(overlap(val,keep[names[j]])>1e-5)
    print('narrow phase / intersections over 1e-5 mm3',checked,hit)
    assert checked==118 and hit==0
    # Capture-stage stack limits. Effective engagement at the worst corner in mm.
    thread=7.90-5.05-.05-1.65-.60
    print('capture minimum effective mm / pitches',round(thread,3),round(thread/.4,3))
    # Service axis is +U, at yaw 46 degrees. These perturbations do not model threads.
    park={k:q.translate((0,0,-1040.7)).rotate((0,0,0),(0,0,1),-46)
          for k,q in tagged(keeper,'park').items()}
    gate,pin3=park['T8_gate'],park['T8_cross']
    screw=park['C7_M2x8_0']
    tool=tagged(keeper,'tool')
    t=sum(q.Volume()*({'T8_gate':.0078}.get(k,.0027 if k in ('T8_core','T8_lid','T8_body') else .008))
          for k,q in tool.items())
    print('tool mass g / parked screw and pin radial or axial gaps mm',
          round(t,5),round(screw.distance(gate),4),round(pin3.distance(gate),4))
    volumes=[overlap(screw.translate((-.2,0,0)),gate),overlap(pin3.translate((.25,0,0)),gate),
             overlap(pin3,gate.rotate((0,0,0),(1,0,0),1))]
    print('common mm3 at screw -0.20 mm, pin +0.25 mm, gate +1 deg',*[round(x,5) for x in volumes])
    assert min(volumes)>.4
    # A nominal axial range must also admit the transverse pin. Bore radii 1.68 and 1.70.
    rises=(3.75,4.25,4.50)
    print('straight pin, best lateral slack at rises 3.75/4.25/4.50 mm',
          *[round(.18+.20-abs(x-4.25),3) for x in rises])
    for angle in (0,-5,-10,-15):
        g=gate.rotate((0,0,0),(1,0,0),angle)
        for key,part in park.items():
            if key not in ('T8_gate','T8_cross','T8_nut') and near(bbox(g),bbox(part)):
                assert overlap(g,part)<1e-5,key
        assert (overlap(g,pin3)>1e-5)==(angle!=0)
    print('reverse rotation unobstructed at 4 sampled poses with cross pin removed')


    # Two separate intersections with a shared witness detect a false Boolean zero.
    upper=new['B2_upper_1_1'].rotate((0,0,0),(0,0,1),1)
    lower=new['B2_lower_1_1']
    sphere=cq.Solid.makeSphere(.1,(75,115,936),angleDegrees1=-90)
    v1,v2=overlap(upper,sphere),overlap(lower,sphere)
    assert min(v1,v2)>sphere.Volume()-.000001
    print('yaw 1 deg, direct Boolean and shared witness volumes mm3',
          *[round(x,8) for x in (overlap(lower,upper),v1,v2)])
    # Check the constant-power balance from dissipation, including the head Pi once.
    head_power=rows(d/'interfaces/power.csv')
    assert len(head_power)==64
    for r in head_power:
        e,i,ohms,eta,v,w=[float(r[n]) for n in ('source_V','input_A','path_ohm',
                                                'efficiency','terminal_V','output_W')]
        assert abs(e-ohms*i-v)<.00002 and abs(i*v*eta-w)<.0003
    excess=[r for r in head_power if float(r['input_A'])>4]
    print('head over 4 A / 64',len(excess),'cases',sorted(set(r['case'] for r in excess)))
    # Stored print records are arithmetic inputs, not instructions to a slicer.
    bindings=rows(d/'print/bindings.csv')
    with zipfile.ZipFile(d/'print/L8-oriented.zip') as z:
        assert set(z.namelist())=={r['member'] for r in bindings}
        for r in bindings:
            b=z.read(r['member'])
            n=int.from_bytes(b[80:84],'little')
            assert n==int(r['triangles']) and len(b)==84+n*50
            assert sha256(b).hexdigest()==r['sha256']
    print('oriented meshes',len(bindings),'historical labels',dict(Counter(
        r['state'] for r in rows(d/'print/jobs.csv'))))

    stay=new['B2_upper_-1_-1'].rotate((0,0,0),(0,0,1),38.5)
    web=keep['G28_R_web1']
    print('isolated stay to shoulder at 38.5 deg mm',round(stay.distance(web),5))

    # Deck access and zero-reserve tips on the actual parked body.
    mount=rows(d/'review/mount.csv')
    assert len(mount)==8
    deck={**keep,**new}
    extents={k:bbox(v) for k,v in deck.items()}
    def intrudes(q):
        b=bbox(q)
        return sorted(k for k,v in deck.items() if near(b,extents[k]) and overlap(q,v)>1e-5)
    tip_count=Counter()
    for m in mount:
        key=m['fastener']
        b=extents[key]
        x,y=(b[0]+b[3])/2,(b[1]+b[4])/2
        size=8 if 'M8x18' in key else 5
        assert abs(b[2]-(865 if size==8 else 867))<1e-4
        access=cq.Solid.makeCylinder(3 if size==8 else 2.5,80,(x,y,b[5]+.05))
        hits=intrudes(access)
        assert hits==[m['approach_obstructions']] and hits[0].startswith('G2_panel_')
        extra=intrudes(cq.Solid.makeCylinder(size/2,1,(x,y,864)))
        assert '|'.join(extra)==m['one_mm_beyond_plate_hits'].strip('-')
        if extra:
            tip_count[size]+=1
    print('driver obstructions / one mm beyond plate posts M8 M5',len(mount),tip_count[8],tip_count[5])
    assert tip_count=={8:4,5:2}
    yaw=new['B2_upper_1_1'].rotate((0,0,0),(0,0,1),.25)
    pitch=new['L_lug_-1'].rotate((37,0,954),(37,1,954),.25)
    print('yaw and pitch independent .25 deg mm3',round(overlap(yaw,new['B2_lower_1_1']),6),
          round(overlap(pitch,new['B2_lock_-1']),6))
    overhead=489
    group=[masses[k['id']] for k in parts if k['frame']=='P']
    print('planned head g, pitch count, pitch g, remaining g',round(sum(masses.values())+overhead,4),
          len(group),round(sum(group)+169,4),round(2450-169-sum(group),4))

    # Calculate all ten-dimensional axial corners. Pin alignment is separate.
    limits=[(7900,8000),(4950,5050),(0,50),(1550,1650),(0,600),
            (1200,1300),(-50,50),(8350,8450),(1800,2000),(3750,4500)]
    stack=[]
    for length,cover,recess,lift,loss,bearing,offset,roof,cap,rise in product(*limits):
        usable=length-cover-recess-lift
        ledge=bearing+offset
        gap=roof-cap
        stack.append((usable,usable-loss,lift-ledge,ledge+rise+cover-length,
                      length-gap,gap-ledge-rise))
    final=rows(d/'service/tolerances.csv')
    assert len(final)==6 and len(stack)==1024
    for data,t in zip(zip(*stack),final):
        assert min(data)==int(t['minimum_um']) and max(data)==int(t['maximum_um'])
    ledger=rows(d/'service/clearance.csv')
    assert len(ledger)==482 and all((float(r['mm3'])>1e-5)==(r['expect']=='block') for r in ledger)
    print('axial cases / keeper ledger rows / expected stops',
          len(stack),len(ledger),sum(r['expect']=='block' for r in ledger))
    print('max lost limits A at 20 / 18 V',
          *(max(float(r['input_A']) for r in excess if int(r['source_V'])==v) for v in (20,18)))


def operating_point(e,r,p,d):
    # Solve the primary current by bracketing, separately satisfying the branch load.
    def mismatch(i):
        v=e-r*i
        j=(v-sqrt(v*v-.4*d))/.2
        return i-p/v-j, j, v
    lo,hi=0,20
    assert mismatch(lo)[0]<=0<=mismatch(hi)[0]
    for _ in range(60):
        mid=(lo+hi)/2
        if mismatch(mid)[0]>0:
            hi=mid
        else:
            lo=mid
    _,j,v=mismatch(mid)
    assert abs(e*mid-(p+d+r*mid**2+.1*j**2))<1e-7
    return mid,j,v,v-.1*j,e*mid


def power(d):
    cases=rows(d/'source.csv')
    rejected=[]
    for row in cases:
        initial=[float(row[k]) for k in ('E_V','R_ohm','upper_W','drive_W')]
        current,j,bus,branch,w=operating_point(*initial)
        for n,k in zip((current,j,bus,branch,w),('pack_A','drive_A','bus_V','drive_V','source_W')):
            assert abs(n-float(row[k]))<2e-6
        steady=current<=10 and bus>=23 and (not initial[-1] or branch>=22)
        assert steady==bool(int(row['static_10A_23V_22V'])) and row['release']=='0'
        if row['case']=='overlap':
            rejected.append(current)
    assert len(cases)==72 and len(rejected)==6 and min(rejected)>12
    print('EE31 static rows / overlap current min, max A',len(cases),round(min(rejected),5),round(max(rejected),5))
    for ocv,u,p in [(25.6,183.517973,170.454545),(25.6,46,171),(24,46,171)]:
        i,_,v,w,_=operating_point(ocv,.205,u,p)
        print('EE31 OCV,upper,drive => current,bus,drive voltage',ocv,u,p,
              round(i,5),round(v,5),round(w,5))
    duty=((.5,110.78333817,85),(.2,230,0),(.15,82.466,0),(.15,57.1208096,0))
    pilot=3.5*(1/.87-2.88/75)
    def mixed(e,r,extra):
        vals=[operating_point(e,r,p+extra+pilot,b) for _,p,b in duty]
        avg=sum(v[-1]*row[0] for v,row in zip(vals,duty))
        return avg,540/avg,max(v[0] for v in vals),min(v[2] for v in vals)
    for row in rows(d/'energy.csv'):
        results=mixed(*[float(row[k]) for k in ('E_V','R_ohm','extra_W')])
        for n,k in zip(results,('mixed_W','h75','max_pack_A','min_bus_V')):
            assert abs(n-float(row[k]))<2e-6
        print(row['case'],'W h A V',*[round(v,5) for v in results])
    survey=540/operating_point(25.6,.125,duty[0][1]+pilot,85)[-1]
    assert abs(survey-float(rows(d/'energy.csv')[0]['survey_h75']))<2e-6
    print('survey only h',round(survey,5))
    lo,hi=0,5
    for _ in range(48):
        mid=(lo+hi)/2
        if mixed(25.6,.125,mid)[1]>3:
            lo=mid
        else:
            hi=mid
    # 10 A boundary for the arm-only branch. No model of state of charge or temperature.
    print('3 h constant additional W / 10 A arm OCV at 0.205 ohm',
          round(mid,5),round((230+pilot)/10+.205*10,5))
    caps=rows(d/'capacitors.csv')
    assert len(caps)==30
    for row in caps:
        c,e,t=[float(row[k]) for k in ('load_mF','V','target_ramp_ms')]
        assert abs(float(row['stored_J'])-c*e*e/2000)<1e-6
        assert abs(float(row['min_ms_at_2A'])-c*e/2)<1e-6
        assert int(row['fits_2A'])==(c*e/t<=2) and row['release']=='0'
    print('ramp cases',len(caps),'22 mF at 29.4 V, 2 A, ms / J',22*29.4/2,round(.011*29.4**2,5))


def bay(d,base,register):
    pin(d/'parts.csv','a8500be74112092cc66f7319f4884242388d731a0e19b64386df13e7b4762dc8')
    names=rows(d/'parts.csv')
    parts=cq.importers.importStep(str(d/'Fixed31.step')).solids().vals()
    assert len(parts)==len(names)==29
    boxes={}
    mass=0
    for rec,solid in zip(names,parts):
        expected=list(map(float,rec['bounds_mm'].split()))
        assert solid.isValid() and max(abs(x-y) for x,y in zip(expected,bbox(solid)))<.002, rec['id']
        assert abs(float(rec['nominal_mm3'])-solid.Volume())<.01
        mass+=solid.Volume()*float(rec['assumed_g_cm3'])/1000
        boxes[rec['id']]=expected
    walls={'T8_L1_leaf','T8_L1_rear_L','T8_L1_rear_R'}
    fixed={r['id']:base[r['id']] for r in register if r['module']!='03-battery'}
    assert len(fixed)==1989
    broad={n:bbox(s) for n,s in fixed.items() if n not in walls}
    def impacts(s):
        b=bbox(s)
        return {n:round(v,5) for n,c in broad.items()
                if near(c,b) and (v:=overlap(s,fixed[n]))>1e-5}
    # These cap screws are horizontal. The four lower screws are distinct.
    def window(origin,dx,dy,dz):
        return cq.Solid.makeBox(dx,dy,dz,origin)
    def upper(i,j):
        gauge=cq.Solid.makeCylinder(7,205,(53*i,50*j,385),(i,0,0))
        assert not impacts(gauge)
        assert all(overlap(gauge,p)<1e-5 for p in parts if near(bbox(gauge),bbox(p)))
        return sum(overlap(gauge,fixed[n]) for n in walls)
    covered=[upper(i,j) for i,j in product((-1,1), repeat=2)]
    print('upper axial tools, 4 clear after removal, overlap with leaves in place mm3',
          [round(s,5) for s in covered])
    cut=window((136,60,267),20,42,36)
    parallel=[e for e in cut.Edges() if abs(e.Length()-20)<1e-6]
    aperture=fixed['T8_L1_leaf'].cut(cut.fillet(4,parallel))
    charge=window((127,64,271),126,34,29)
    service=window((30,62,312),223,37,48)
    margin=aperture.distance(charge)
    conflict=overlap(aperture,service)
    assert abs(margin-3)<1e-5 and conflict>4795
    print('charge-only opening gap mm / service obstruction mm3',round(margin,5),round(conflict,5))
    pack=parts[0]
    print('EE31 solids / density-accounted g',len(parts),round(mass,4))
    # Straight vertical lift to just clear the pan rim at Z261, no motion implied.
    height=261-bbox(pack)[2]
    gap=405-bbox(pack)[5]
    blocked=impacts(pack.translate((0,0,height)))
    print('bare pack lift / overhead mm',round(height,4),round(gap,4),'overlaps mm3',sorted(blocked.items()))
    assert {'R28_rib','rib-10','T29_frame'}<=blocked.keys()
    for x,y in product((-38,38),(-50,50)):
        tool=cq.Solid.makeCylinder(7,123,(x,y,100))
        assert overlap(tool,fixed['C30_crossmember'])>380
    # Geometric alternative only. Exclude four anchor gauges and the three leaves.
    # Sweep rectangular supersets, first up 5.5 then forward 340. All other items retained.
    paths=0
    for name,(x,y,z,X,Y,Z) in boxes.items():
        if name.startswith('slot_anchor'):
            continue
        u=cq.Solid.makeBox(X-x,Y-y,Z-z+5.5,(x,y,z))
        v=cq.Solid.makeBox(X-x+340,Y-y,Z-z,(x,y,z+5.5))
        assert not impacts(u) and not impacts(v),name
        paths+=2
    # The rearward direction fails even for the rectangular charge housing itself.
    x,y,z,X,Y,Z=boxes['charge_housing']
    rear=cq.Solid.makeBox(X-x+340,Y-y,Z-z,(x-340,y,z+5.5))
    rear_hit=impacts(rear)['T9_rear_L']
    print('blocked lower straight tools 4 / clear lift and forward envelope checks',paths,
          'rear charge housing vs rail mm3',rear_hit)
    assert paths==50 and rear_hit>1200

    # A straight segment evaluated only at stroke endpoints can miss the curved return.
    bend=cq.Solid.makeTorus(36,2.75,(84,76,372),(0,1,0))
    arc=bend.intersect(cq.Solid.makeBox(40,10,40,(84,71,332)))
    for stroke in (20,29,35):
        tube=cq.Solid.makeCylinder(2.75,46,(120+stroke,76,372))
        clash=overlap(tube,fixed['T8_L1_leaf'])
        curved=overlap(arc.translate((stroke,0,0)),fixed['T8_L1_leaf'])
        print('return stroke / straight mm3 / curved mm3',stroke,round(clash,5),round(curved,5))
        assert (clash>1)==(stroke==29) and (curved>1)==(stroke>20)
    assert len(rows(d/'clearance.csv'))==150


def flange(load,theta):
    # Static fixture with right fore station and aft low left flange bolt absent.
    # Solve the surviving support triangle by moments, then use centroid shear.
    m,x,y,z=load
    a,b,h=94,138.175,158
    w=4.5*9.81*m
    fx,fy=w*cos(radians(theta)),w*sin(radians(theta))
    right=(w-(w*y+(z-h)*fy)/b)/2
    fore=(w+(w*x+(z-h)*fx)/a)/2
    down=[w-right-fore,fore,right]
    nodes=np.array([[-a,b],[a,b],[-a,-b]])
    cx,cy=nodes.mean(axis=0)
    offsets=nodes-[cx,cy]
    k=((x-cx)*fy-(y-cy)*fx)/(offsets**2).sum()
    force=np.zeros(3)
    moment=np.zeros(3)
    for i in (0,1):
        dx,dy=offsets[i]
        r=np.array([fx/3-k*dy,fy/3+k*dx,-down[i]])
        force-=r
        moment-=np.cross((nodes[i,0]+8,b-206,h-70.5),r)
    fx,fy,fz=force
    mx,my,mz=moment
    tension=(fy-mz/37)/2
    bolts=np.array([[-37,22.5],[37,-22.5],[37,22.5]])
    cx,cz=bolts.mean(axis=0)
    k=(-my+cz*fx-cx*fz)/((bolts-[cx,cz])**2).sum()
    shear=hypot(-fx/3+k*(22.5-cz),-fz/3-k*(-37-cx))
    return tension,shear,hypot(max(tension,0),sqrt(3)*shear)


def frame(d,base):
    f=d/'results'
    pin(f/'Direct.zip','651df35ae3185a6b5ccff06eddb8243231164105b34edf924b636cf4e00a4c23')
    solids=read_brep(f/'Direct.zip')
    direct={r['id']:s for r,s in zip(rows(f/'add.csv'),solids,strict=True)}
    assert len(direct)==84
    gaps=[]
    hits=[]
    for side,sign in (('L',1),('R',-1)):
        tire=base[f'G25_{side}_tire']
        plate=direct[f'D31_{side}_outer']
        for i in (2,3):
            screw=direct[f'D31_{side}_main{i}_screw']
            assert screw.distance(tire)<1e-5
            hits.append(overlap(screw,tire.translate((0,-.1*sign,0))))
        for key,i in product(('aft','fore'),(0,1)):
            bolt=base[f'G25_{side}_{key}_M8_{i}']
            gaps.append(bolt.distance(plate))
            assert overlap(bolt.translate((0,.1*sign,0)),plate)>2
    assert min(hits)>5.74 and max(abs(v-.0625) for v in gaps)<1e-5
    print('S31 direct solids / tire clashes after 0.1 mm / minimum mm3 / M8 gaps / minimum mm',
          len(direct),len(hits),round(min(hits),5),len(gaps),round(min(gaps),5))
    fit=[r for r in rows(f/'fit.csv') if float(r['overlap_mm3'])>.001]
    tools=[r for r in rows(f/'tools.csv') if float(r['overlap_mm3'])>.001]
    print('reported fit hits / volume mm3 / obstructed tool paths excluding clearance reservation',
          len(fit),round(sum(float(r['overlap_mm3']) for r in fit),4),
          len({r['test'] for r in tools if r['part']!='D24_exclusion'}))
    # No implied concurrent head or power substitution in this ledger.
    delta=rows(f/'changes.csv')
    for r in rows(f/'budget.csv'):
        kg=[float(v['kg']) for v in delta]
        added=sum(x*(1.1 if r['tier']=='wide' and x>0 else 1) for x in kg)
        assert abs(float(r['S30_kg'])+added-float(r['total_kg']))<2e-6
    state=next(r for r in rows(f/'states.csv') if r['tier']=='wide' and float(r['removed_kg'])==0)
    load=[float(state[k]) for k in ('S31_kg','x_mm','y_mm','z_mm')]
    m,x,y,z=load
    # R1 absent. Compressive R0 at x=-72. L0 and L1 remain at x=-62 and 62.
    theta=-atan2(134,250)
    for height in (147,208,315):
        X,Y=x+(z-height)*cos(theta),y+(z-height)*sin(theta)
        R0=(125-Y)/250
        L0=(62-X-134*R0)/124
        assert R0>0
        force=-4.5*m*9.81*L0
        print('adverse uplift, Z mm / L0 N',height,round(force,4))
        record=next(r for r in rows(f/'positions.csv') if int(r['Z'])==height and
                    r.get('tier','wide')=='wide' and float(r.get('removed_kg',0))==0 and
                    (r['lost'],r['post'],r['shifted'],r['dx'])==('R1','L0','R0','-10'))
        assert abs(float(record['axial_N'])-force)<.001
    T,V,Q=flange(load,-24)
    record=next(r for r in rows(f/'wheel-peaks.csv') if (r['case'],r['lost'])==('az_R1_L','aft_low'))
    assert abs(Q-float(record['peak_equiv_N']))<.001 and Q>21200
    assert abs(float(record['at_eq_T_N'])-T)<.001 and abs(float(record['at_eq_V_N'])-V)<.001
    print('dual loss, same bolt at -24 deg, tension / shear / equivalent N',
          *[round(v,5) for v in (T,V,Q)])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Run without Python optimization')
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--head',type=Path,help='L8 study directory')
    ap.add_argument('--frame',type=Path,help='S31 study directory')
    ap.add_argument('--power',type=Path,help='EE31 power output directory')
    ap.add_argument('--bay',type=Path,help='EE31 fit output directory generated with --step')
    args=ap.parse_args()
    if not any(vars(args).values()):
        ap.error('Specify one or more study directories')
    root=Path(__file__).resolve().parents[2]
    if args.head or args.frame or args.bay:
        pin(root/'cad/parts.csv','a953e1f41f9327ae8f9dc97c0417ffbbfe2c22795593163bc8547ecd3f5d9a50')
        pin(root/'cad/assembly.zip','ea5aa8b956abfd7414cc8233b25ba882d7dbc81c5b91636df28d951291dd7ccc')
        register=rows(root/'cad/parts.csv')
        base=main_model(root)
    if args.head:
        head(args.head,base,register)
    if args.power:
        power(args.power)
    if args.bay:
        bay(args.bay,base,register)
    if args.frame:
        frame(args.frame,base)
