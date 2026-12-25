"""Stationary carrier conflicts, stock proxies and raised sightline comparison."""
from optic import *


def run():
    old,new=read()
    sweeps={
        'pack_plus3':box(-118.5,148.5,-87.5,87.5,162,380),
        'terminals':box(-115.5,145.5,-84.5,84.5,377,402),
        'lift_installed':box(-115.5,145.5,-84.5,84.5,165,781),
        'fixture_if_installed':box(-126,156,-90,90,185,833),
        'front_plenum':box(-115,637,-60,102,223,403)}
    for s in (-1,1):
        for t in (-1,1):sweeps[f'tool_{s}_{t}']=cz(9.5,390,900,40*s,t*101)
    data=[]
    for k,q in sweeps.items():
        hits=Counter()
        gap=(1.e9,'')
        for n,p in new.items():
            a=bb(q);b=bb(p)
            if np.maximum(a[:3]-b[3:],b[:3]-a[3:]).max()>gap[0]:continue
            d=p.distance(q)
            gap=min(gap,(d,n))
            if d<1.e-5:
                vol=sum(abs(z.Volume())for z in p.intersect(q).Solids())
                if vol>1.e-5:hits[n]+=vol
        data.append(dict(case=k,nearest=gap[1],gap_mm=round(gap[0],5),overlap_mm3=round(sum(hits.values()),5),clashes='|'.join(sorted(hits))))
    emit(Q/'bay.csv',data)
    mat={r['id']:r for r in rows(D/'design/change.csv')}
    loads=[]
    for front in (True,False):
        names=[k for k in new if mat[k]['line']!='SN20'and (not(k.startswith(('CR','Rear')) or k in ('LaserR','Aft')))==front]
        weights={'Depth':127.6,'LaserF':110,'LaserR':110}
        total=mx=mz=0
        for k in names:
            c=np.array(new[k].Center().toTuple())
            g=weights[k]if k in weights else float(mat[k]['proxy_g'])
            mx+=g*c[0];mz+=g*c[2];total+=g
        for a in (1,4.5):
            f=total*.001*a*9.80665
            lever=abs(mx/total-(72 if front else -106.6))
            loads.append(dict(end='fore'if front else 'aft',g=round(total,3),centroid_x=round(mx/total,2),centroid_z=round(mz/total,2),
                              factor=a,vertical_N=round(f,3),moment_Nm=round(f*.001*lever,3)))
    emit(Q/'loads.csv',loads)
    # Parked folded-arm reference with raised axes and full plate exclusions.
    parts={k:q for k,q in (old|new).items() if not k.startswith(('Laser','CF','CR')) and k not in ('Aft','Front') and not(k.startswith('G25_')and k.endswith(('_tool','_sweep')))}
    parts['aft_plate']=box(-172.6,-166.6,-42,42,603,687)
    parts['front_plate']=box(166,172,-73,73,614,720)
    b={r['id']:np.fromstring(r['bounds_mm'],sep=' ')for r in rows(L8/'review/positions.csv')+rows(L9/'cad/register.csv')}
    body=rays(parts,b)[0]
    comp=[]
    for radius in (500,1000,2000):
        shadow=[]
        for a in range(360):
            hits=[]
            for x,z in ((219.,648.8),(-214.,637.8)):
                v=np.r_[radius*vec(a)-[x,0],0.]
                hits.append(body([x,0,z],v,high=np.linalg.norm(v))[1])
            if '.'not in hits:
                shadow.append(a)
                comp.append(dict(radius=radius,deg=a,fore=hits[0],aft=hits[1]))
        print(radius,len(shadow),spans(shadow))
    emit(Q/'raised.csv',comp)


if __name__=='__main__':run()
