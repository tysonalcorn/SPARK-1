"""Rigid sweeps and separate R38 contact challenge. Never run a device."""
from check import *
import math
def sweep(folder):
    p,b,g,h,t=loadall(folder)
    with zipfile.ZipFile(DOUT/'seats.zip')as z:
        p.update(dict(zip(z.read('parts.txt').decode().splitlines(),solids(z,'parts'),strict=True)))
    m={r['id']:float(r['g'])for r in rows(DOUT/'old.csv')if r['action']!='remove'}
    m.update({r['id']:float(r['g'])for r in rows(DOUT/'new.csv')})
    for r in rows(DOUT/'seats.csv'):m[r['id']]+=float(r['g_delta'])
    # Use a radial bound over actual CAD mesh vertices for retained upper, including antenna.
    # Exclude fixture posts for kinematic evaluation only. This is not a proposed release.
    records=[]
    for a in ['upper','pitch','carrier','link','rotating','park','stator','fixed']:
        keys=[k for k in g if g[k]==a]
        mass=sum(m[k]for k in keys)
        cg=sum(np.array(p[k].Center().toTuple())*m[k]for k in keys)/mass
        r=0
        for k in keys:
            pts=p[k].tessellate(.05,.15)[0]
            r=max(r,max(hypot(v.x,v.y)for v in pts))
        rec=dict(group=a,n=len(keys),mass_g=round(mass,5),cx=round(cg[0],4),cy=round(cg[1],4),cz=round(cg[2],4),lo=min(b[k][2]for k in keys),hi=max(b[k][5]for k in keys),mesh_radius=round(r,5))
        print(rec,flush=True)
        records.append(rec)
    emit(DOUT/'groups.csv',records)
    # Body-only radial witnesses. AABB used for fixed body, padded moving volume selected above mesh.
    fixed={k:v for k,v in b.items()if k in p and k not in g}
    bounds=[]
    for row in records[:5]:
        rad=math.ceil(row['mesh_radius']+1)
        a=row['group']
        candidates={k:hypot(max(z[0],-z[3],0),max(z[1],-z[4],0))for k,z in fixed.items()if z[5]>=row['lo'] and z[2]<=row['hi']}
        low=min(candidates,key=candidates.get)
        bounds.append(dict(group=a,R_bound=rad,body=low,body_AABB_R=round(candidates[low],5),remaining=round(candidates[low]-rad,5)))
    emit(DOUT/'radial.csv',bounds)
    # Annular checks against adapters, housing, guard and clamps. Suppress intended bearings.
    zones=[]
    static={k:p[k]for k in g if g[k]in ('fixed','stator')}
    for name,ro,ri,z,Z in [('turn',35,16.5,899.701,909.9),('pad',35,17,909.9,926),
             ('plate',135,15,926,930),('hardware',135,18.5,930,930.31),
             ('mechanism',135,0,930.31,975),('shell',202,0,977.7,1220)]:
        probe=ring(ro,ri,z,Z)if ri else cz(ro,z,Z)
        con=Scene(static).check(probe)
        zones.append(dict(id=name,ro=ro,ri=ri,z=z,Z=Z,hits=len(con),names=' '.join(con),volume=round(sum(con.values()),4)))
    emit(DOUT/'zones.csv',zones)
    # The original drawing lacks a complete trigger profile. Include a separate folded return case.
    obs=Scene({k:q for k,q in static.items()if k.startswith('U13_case_')})
    tabs=[('low',box(34,53.8,-3,3,900.8,902.8)),
          ('fold',box(34,53.8,-3,3,909.1,909.5).fuse(box(53.4,53.8,-3,3,900.4,909.5))),
          ('short_limit',box(34,40.5,-3,3,900.8,909.5))]
    tests=[]
    for lab,v in tabs:
        for a in range(360):
            con=obs.check(rotated(v,a))
            tests.append(dict(profile=lab,angle=a,hits=len(con),parts=' '.join(con),mm3=round(sum(con.values()),5)))
        print('tab',lab,sum(i['hits']>0 for i in tests if i['profile']==lab),flush=True)
    emit(DOUT/'triggers.csv',tests)
    # Opposed simultaneous X withdrawal. Discrete samples only.
    target=Scene({k:q for k,q in p.items()if not k.startswith(('U13_skin','U13_cover'))})
    trials=[]
    for k,q in h.items():
        if not k.startswith('U13_skin'):continue
        s=1 if q.Center().x>0 else -1
        for d in [0,1,2,5,10,25,50,100,155,200,300]:
            con=target.check(q.translate((s*d,0,0)))
            trials.append(dict(id=k,dx=s*d,hits=len(con),names=' '.join(con),mm3=round(sum(con.values()),5)))
    emit(DOUT/'skins.csv',trials)
    # Isolate the pitch-payload mass and the entire rotating stack. Known internal vendor mass stays on fixed side.
    def aggregate(sel):
        M=sum(m[k] for k in g if g[k]in sel)
        cg=sum(np.array(p[k].Center().toTuple())*m[k] for k in g if g[k]in sel)/M
        return M/1000,cg
    kg,c=aggregate(['upper','pitch','carrier','rotating','link'])
    kgp,cp=aggregate(['upper','pitch'])
    print('moving',kg,c,'pitch',kgp,cp)
    loads=[]
    for ag in [1.,2.,4.5]:
        N=kg*ag*9.80665
        loads.append(dict(factor=ag,rotating_kg=round(kg,6),x=round(c[0],4),y=round(c[1],4),z=round(c[2],4),axial=round(N,5),
                    axial_ecc_Nm=round(N*hypot(*c[:2])/1000,5),side_Nm=round(N*(c[2]-909.9)/1000,5),
                    combined_Nm=round(N*(hypot(*c[:2])+c[2]-909.9)/1000,5),pitch_kg=round(kgp,6),pitch_X=round(cp[0],4),pitch_Z=round(cp[2],4)))
    emit(DOUT/'load.csv',loads)
    contact(kg,c)
def contact(kg,c):
    # Inverse statics over a tripod. The lateral load is distributed by a rigid shear centre model.
    # Gravity sign adverse (reverse). Local foot moment fraction beta. No prescribed clamp.
    stations=np.array([(52.7*a,50*b)for a,b in corners(1)])
    A=math.pi*(6**2-2.8**2)
    I=math.pi*(6**4-2.8**4)/4
    ang=np.array(list(range(360))+[48.01])*np.pi/180
    out=[]
    for label,mass,cg,H in [('prior',2.45,np.array([31.,-4.]),157.),('placed',kg,c[:2],c[2]-877.7)]:
        N=mass*4.5*9.80665
        F=N*np.array([np.cos(ang),np.sin(ang)]).T
        for removed in range(4):
            xy=np.delete(stations,removed,axis=0)
            r=xy-xy.mean(axis=0)
            e=cg-xy.mean(axis=0)
            lever=e[0]*F[:,1]-e[1]*F[:,0]
            V=F[:,None,:]/3+np.column_stack((-r[:,1],r[:,0]))[None,:,:]*lever[:,None,None]/np.sum(r*r)
            assert np.allclose(V.sum(axis=1),F)
            for beta in [0,.5,1]:
                R=np.linalg.solve(np.vstack([np.ones(3),xy.T]),np.vstack([-N*np.ones(len(F)),(-N*cg+F*(H-48.3*beta)).T])).T
                assert np.allclose(R.sum(axis=1),-N)
                M=beta*48.3*np.linalg.norm(V,axis=2)
                for clamp in [0,500,1500]:
                    pressure=(clamp+R)/A-M*6/I
                    u,j=np.unravel_index(np.argmin(pressure),pressure.shape)
                    out.append(dict(model=label,loss=removed,beta=beta,preload_N=clamp,negative_cases=int(np.count_nonzero(pressure<0)),n=pressure.size,worst_deg=round(math.degrees(ang[u]),2),
                                    x=xy[j,0],y=xy[j,1],axial_N=round(R[u,j],4),shear_N=round(np.linalg.norm(V[u,j]),4),
                                    min_edge_MPa=round(pressure[u,j],4),maximum_tension_N=round(-R.min(),4)))
    emit(DOUT/'pressure.csv',out)
if __name__=='__main__':sweep(Path(sys.argv[1]))
