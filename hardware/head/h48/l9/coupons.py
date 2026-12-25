"""Extract one fastening pair and one split station. No manufacturing instructions."""
from model import *
from itertools import product
from math import pi
import tempfile


def thread(out):
    # Design intake ranges for screening. Do not interpret the last column as an allowable.
    cases=[]
    for spec,span,length,pitch,d,allow,entry in [
        ('8 broad',.42,18,1.25,6.647,2.,.50),('8 screened',.15,18,1.25,6.647,1.25,.50),
        ('5 broad',.35,16,.8,4.134,2.,.50),('5 screened',.15,16,.8,4.134,1.25,.50)]:
        grades=spec.endswith('screened')
        dh=.05 if grades else .10
        dw=.05 if grades else .20
        pack=(1.6-dw,1.6+dw) if length==18 else (0.,)
        for l,a,w,p,loss,mouth in product((length-span,length+span),(8-dh,8+dh),pack,
                                         (10-dh,10+dh),(0.,pitch*allow),(0.,entry)):
            gross=l-a-w
            # Female thread credited only below the pilot. Impose second-end exclusion.
            full=min(gross-loss,p-entry)-mouth
            shear=.5*pi*d*full
            normal=692.12805 if length==18 else 0.
            cases.append(dict(spec=spec,length=l,deck=a,shim=w,plate=p,terminal_loss=loss,entry_loss=mouth,
                       gross=round(gross,6),tip_inset=round(p-gross,6),usable=round(full,6),pitches=round(full/pitch,5),
                       ideal_shear_mm2=round(shear,4),direct_plus_pry_MPa=round(normal/shear,4)if normal else 'no credit'))
    emit(out/'threads.csv',cases)
    for spec in dict.fromkeys(r['spec'] for r in cases):
        print(spec,*[min(r[k]for r in cases if r['spec']==spec)for k in ('gross','tip_inset','usable','pitches','ideal_shear_mm2')])
    # Two formed heads. Limit cases, no preload rating.
    rows1=[]
    for length,seat,bearing,withdraw,head,pin,diameter in product((15.85,16.15),(33.9,34.1),(26.7,26.9),
            (9.9,10.3),(2.8,3.0),(48.9,49.1),(1.55,1.65)):
        tip=seat-length
        rows1.append(dict(length=length,seat=seat,datum=bearing,withdraw=withdraw,head=head,pin=pin,diameter=diameter,
                         pocket_floor_gap=round(tip-16.6,4),withdrawn_gap=round(tip+withdraw-bearing,4),
                         pin_gap=round(pin-diameter/2-seat-withdraw-head,4)))
    emit(out/'door-stack.csv',rows1)
    print('cap minima',[min(r[k]for r in rows1)for k in ('pocket_floor_gap','withdrawn_gap','pin_gap')])


def coupon(out):
    out.mkdir(exist_ok=True,parents=True)
    thread(out)
    keep,new=staged(HERE/'cad')
    # +X +Y station. Preserve each mating datum. The F3 pilot is integral.
    pair=box(43,81,127,149,864,890)
    joint=box(10,75,129,161,893,920)
    data={}
    for k,q in (keep|new).items():
        if k in ['L_base','U24_neck1','N9_M8_1_1','N9_M5_1_1','N9_shim_1_1']:
            data[k]=(one(q.intersect(pair)),'pair','')
        if k in ['N9_fixed_1_1','N9_door_1_1','N9_insert_1_1_908','N9_cap_1_1_908',
                 'N9_rivet_1_1_908_1','N9_rivet_1_1_908_-1']:
            data[k]=(one(q.intersect(joint)),'closure','')
    assert len(data)==11
    pack(data,out/'coupons.zip')
    emit(out/'coupons.csv',[dict(id=k,stage=m,mm3=round(q.Volume(),5),bounds=' '.join('%.5f'%a for a in bb(q)))for k,(q,m,r)in data.items()])
    # Trial insert receiver blank. The catalog seating diameter still requires a qualification coupon.
    core=data['N9_fixed_1_1'][0]
    printable={'door':data['N9_door_1_1'][0]}
    for pilot in (4.,4.1,4.2):
        q=core.fuse(cx(2.5,20.5,26.8,908)).cut(cx(pilot/2,16.5,27,908))
        printable['pilot-'+str(pilot)]=one(q.clean())
    checks=[]
    with tempfile.TemporaryDirectory()as tmp,zipfile.ZipFile(out/'trials.zip','w')as z:
        for key,q in printable.items():
            f=Path(tmp)/(key+'.stl')
            lo=bb(q)
            shift=np.array([128,128,0]) - [(lo[0]+lo[3])/2,(lo[1]+lo[4])/2,lo[2]]
            item=q.translate(tuple(shift))
            item.exportStl(str(f),tolerance=.018,angularTolerance=.08,relative=False,parallel=False)
            raw=f.read_bytes()
            t=np.frombuffer(raw,dtype=[('normal','<f4',3),('v','<f4',(3,3)),('end','<u2')],offset=84)['v'].astype(float)
            vertices,inv=np.unique(t.reshape(-1,3),axis=0,return_inverse=True)
            ids=inv.reshape(-1,3)
            edges=np.stack((ids,np.roll(ids,-1,axis=1)),axis=2).reshape(-1,2)
            assert len(np.unique(edges,axis=0))==len(edges)
            assert set(map(tuple,edges))==set(map(tuple,edges[:,::-1]))
            v=(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])*t[:,0]).sum()/6
            assert abs(v/q.Volume()-1)<.001 and vertices.min()>=-.0001 and vertices.max()<=256
            z.writestr(zipfile.ZipInfo(f.name),raw,compress_type=8)
            checks.append(dict(mesh=f.name,triangles=len(t),relative_error=round(v/q.Volume()-1,8),
                          translation_mm=' '.join('%.5f'%d for d in shift),extents_mm=' '.join('%.5f'%d for d in np.ptp(vertices,axis=0))))
    emit(out/'trials.csv',checks)
    print('Stages',len(data),'mesh trials',len(checks))


if __name__=='__main__':
    coupon(Path(sys.argv[1]))
