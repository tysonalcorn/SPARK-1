# SPDX-License-Identifier: MIT
"""Negative fit test only. No mounting or integrated hardware is produced."""
from common import get,read,write,member
import cadquery as cq
import io,sys,math,collections
from pathlib import Path
def analyze(src,out):
    parts=read(get(src,'parts.csv'))
    solids=cq.Shape.importBrep(io.BytesIO(member(src,'assembly.zip','assembly.brep'))).Solids()
    assert len(parts)==len(solids)==2033
    def bounds(s):
        b=s.BoundingBox()
        return (b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax)
    def box(b):
        return cq.Solid.makeBox(*(b[i+3]-b[i] for i in range(3)),pnt=b[:3])
    shell=[]; allkeep=[]
    for r,s in zip(parts,solids):
        b=bounds(s)
        assert max(abs(x-y)for x,y in zip(b,map(float,r["bounds_mm"].split())))<.021
        # Remove only the legacy carrier and battery subsets. Keep structural and exterior witnesses.
        if r['module'] not in ('02-carriers','03-battery'):
            allkeep.append((r,s,b))
            if r['module']=='08-shell':shell.append((r,s,b))
    print(len(allkeep),'retained',len(shell),'shell',flush=True)
    # Cylinders are occupancy reservations. The LiDAR band only flags occupied volume outside the OEM body.
    gauges={
        'Apollo core':cq.Solid.makeCylinder(261.5,277),
        'Apollo LiDAR':cq.Solid.makeCylinder(520,35,(0,0,202)).cut(cq.Solid.makeCylinder(261.5,39,(0,0,200))),
        'Hermes48':box((-232.5,-272.5,0,232.5,272.5,357))
    }
    rows=[]; summary=[]
    for label,g in gauges.items():
        b=bounds(g);n=hits=0
        for r,s,q in allkeep:
            if any(q[i+3]-b[i]<1e-6 or b[i+3]-q[i]<1e-6 for i in range(3)):continue
            n+=1
            # Sweep of occupied reservations at the original centered position, no provider solids.
            if label=='Apollo core' and sum(max(q[i],-q[i+3],0)**2 for i in (0,1))>=261.5**2:v=0.
            elif label=='Apollo LiDAR' and sum(max(abs(q[i]),abs(q[i+3]))**2 for i in (0,1))<=261.5**2:v=0.
            else:
                obj=s.intersect(g)
                v=sum(abs(t.Volume()) for t in obj.Solids())
                if v>1e-4:assert obj.isValid()
            hit=int(v>1e-4);hits+=hit
            rows.append(dict(keepout=label,position=r['position'],part=r['id'],module=r['module'],overlap_mm3=v,flag=hit))
        for module in ['all']+sorted({r['module']for r,s,q in allkeep}):
            sel=[r for r in rows if r['keepout']==label and (module=='all' or r['module']==module)]
            summary.append(dict(keepout=label,module=module,retained=sum(module=='all' or r['module']==module for r,s,b in allkeep),box_candidates=len(sel),flagged=sum(r['flag']for r in sel)))
        print(label,n,hits,flush=True)
    write(out,'occupancy',rows);write(out,'locations',summary)
    # Side ray challenge. Off-axis flags require a full 3-D sensor frustum review.
    ray=[]
    for axis in (1,-1):
        for r,s,q in allkeep:
            far=max(axis*q[0],axis*q[3])
            if far<=208 or q[5]<=277: continue
            ynear=max(0,q[1],-q[4])
            if ynear>math.tan(math.radians(147/2))*(far-208):continue
            top=76+(far-208)*math.tan(math.radians(71))
            ray.append(dict(front_sign=axis,position=r['position'],id=r['id'],x_far=far,y_near=ynear,z_min_above_deck=max(277,q[2]),keepout_z=top,box_warning=int(top>max(277,q[2]))))
    write(out,'vision',ray)
if __name__=='__main__':analyze(*sys.argv[1:])
