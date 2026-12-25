"""Reaction and floor boundary checks. The restraint comparison is not a floor operating point."""
from shared import *
from math import hypot, atan2, degrees
from itertools import product
states={'S30':read(B/'supported.csv'), 'S31':read(D/'states.csv')}
ledger=read(D/'budget.csv')
layout=[
    ('S30','post',62,125,208),
    ('S30','reference',62,125,147),
    ('S30','wide_ideal_only',94,114,147),
    ('S31','first_key',62,125,315),
    ('S31','post_reference',62,125,208),
    ('S31','sleeve_plane',94,138.175,158)]
g=9.81
demands=[('gravity',1,0,0), ('deceleration',1,.45,0),
         ('contact',1,0,22.2), ('restraint',3,3*g,0)]
def geometry(r,frame):
    return [float(r[k]) for k in (frame+'_kg','x_mm','y_mm','z_mm')]
rows=[]
for frame,label,a,b,h in layout:
    anchors=dict(zip(['L0','L1','R0','R1'],[(-a,b),(a,b),(-a,-b),(a,-b)]))
    for r,(name,down,acc,f) in product(states[frame],demands):
        m,x,y,z=geometry(r,frame)
        if frame=='S30' and label=='post':
            # The lower crossmember acts below this cut. Match the public S30 face convention.
            moments=m*np.array([1.,x,y,z])
            for rec in read(B/'swap.csv'):
                scale={'C30_crossmember':1.1 if r['tier']=='wide' else 1.,
                       'K29_ring':.05 if r['tier']=='wide' else 0.}.get(rec['id'],0.)
                moments-=scale*abs(float(rec['ledger_kg']))*np.r_[1.,np.fromstring(rec['center'],sep=' ')]
            m,*xyz=moments
            x,y,z=np.asarray(xyz)/m
        V=m*g*down
        U=m*acc*(z-h)+f*(1219-h)
        rhs=np.array([[V,0.,0.],[V*x,U,0.],[V*y,0.,U]])
        candidates=[]
        for gone in anchors:
            survivor=[k for k in anchors if k!=gone]
            A=np.array([[1.,*anchors[k]] for k in survivor]).T
            reactions=np.linalg.solve(A,rhs)
            assert np.max(abs(A @ reactions-rhs))<1e-6
            for site,(dead,xc,ys) in zip(survivor,reactions):
                # Direction of minimum compression, with gravity contributing at the actual mass centroid.
                candidates.append((1.5*(hypot(xc,ys)-dead),gone,site,degrees(atan2(-ys,-xc)) if U else 0.))
        uplift,gone,site,angle=max(candidates)
        exact=.75*(V*(abs(x)/a+abs(y)/b)+abs(U)*hypot(1/a,1/b))
        assert abs(uplift-exact)<1e-6
        rows.append(dict(frame=frame,plane=label,a_mm=a,b_mm=b,z_mm=h,tier=r['tier'],battery_out_kg=r['removed_kg'],
                         case=name,missing=gone,governing=site,angle_deg=round(angle,4),factored_uplift_N=round(uplift,4)))
faces=read(B/'face.csv')
assert abs(max(x['factored_uplift_N'] for x in rows if x['plane']=='post' and x['case']=='restraint')
           - max(float(x['uplift_N']) for x in faces if x['frame']=='S30' and x['dx']=='0'))<.001
out('boundary',rows)
for frame,label,*_ in layout:
    print(frame,label,[max(r['factored_uplift_N'] for r in rows if r['frame']==frame and r['plane']==label and r['case']==c) for c,*_ in demands])
front=max(txtb(r)[3] for k,r in ref.items() if k.endswith(('_front_sweep','_tire')) and k.startswith('G25_'))
rear=min(txtb(r)[0] for r in ref.values())
assert np.isclose(front,240) and np.isclose(rear,-257)
assert min(txtb(r)[0] for r in read(D/'add.csv'))>=rear
floor=[]
for frame,table in states.items():
    for item in ledger:
        if item['scope']!='base targets':continue
        r,=[t for t in table if t['tier']==item['tier'] and t['removed_kg']=='0']
        m,x,y,z=geometry(r,frame)
        M=float(item['S30_kg' if frame=='S30' else 'total_kg'])
        # Assign every unlocated kg to the most favorable possible position (rear, floor level).
        x0=(m*x+(M-m)*rear)/M
        z0=m*z/M
        line=x0+z0
        unbalanced=3*g*M*(line-front)/1000
        assert unbalanced>0
        floor.append(dict(frame=frame,tier=r['tier'],base=item['base'],mass_kg=M,
                          upper_kg=m,assumed_X_remaining_mm=rear,front_limit_mm=front,
                          least_resultant_X_mm=round(line,4),minimum_external_Nm=round(unbalanced,4),
                          ratio_at_front_upper_bound=round((front-x0)/z0,5)))
out('floor',floor)
for t in floor:
    if (t['tier'],t['base']) in [('nom','nominal'),('wide','stress')]:print(t)
