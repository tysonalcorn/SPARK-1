# SPDX-License-Identifier: MIT
"""Transfer L25 drift checks only in the conservation region, also test fastener travel.
Arguments: G47 results, L25 extracted, optional output directory. Also run corridor.py.
"""
from check import *
import check
# Clip to z >= 900 for unchanged-neighbor comparison.
rows=rd(g/'parked.csv')
original=dict(zip([r['id']for r in rows],cq.Shape.importBrep(str(g/'parked.brep')).Solids(),strict=True))
panels=read(l/'panels.zip');pick=read(l/'pickup.zip')
rm={r['id']for r in rd(out/'delta.csv') if r['action']=='remove'}
final={k:q for k,q in original.items() if k not in rm}|panels
check.bounds={k:box(q) for k,q in (final|pick).items()}
old=read(l/'reference.zip')
def br(q):
    b=io.BytesIO();q.exportBrep(b);return hashlib.sha256(b.getvalue()).hexdigest()
a=[]
for k,q in final.items():
    if check.bounds[k][5]<900 or k not in old:continue
    ob=old[k]; ref=br(ob); m=br(q)
    a.append([k,int(ref==m),math.dist(box(q),box(ob)),abs(q.Volume()-ob.Volume()),math.dist(q.Center().toTuple(),ob.Center().toTuple())])
print('transferred at Z900',len(a),'matches',sum(r[1]for r in a),flush=True)
write('correspondence','id same_brep box_delta volume_delta centre_delta',a)
print([r for r in a if max(r[2:])>1e-4][:10],flush=True)
checks=[]
pool=dict((k,s) for k,s in final.items() if k not in panels)
for k,p in panels.items():
    checks.append(inspect('parked',p,pool,k))
    pool[k]=p
for i in range(4):
    prefix=f'L{i}_';u,v=direction(i);base=math.degrees(math.atan2(v*111,u*76))
    test=final|{k:h for k,h in pick.items() if k.startswith(prefix)}
    for idx,s in enumerate([-1,1]):
        key=prefix+'M4x16_'+str(idx)
        other={k:q for k,q in test.items()if k!=key}
        for kind,q in [('maximum_cap',along(146.1,150.1,s*6,923.8,3.61)),('runout',along(145.6,146.1,s*6,923.8,2.35)),('fastener_sweep',along(130.1,146.1,s*6,923.8,2).fuse(along(146.1,175.1,s*6,923.8,3.61)))]:
            checks.append(inspect(kind,rz(q,base),other,key))
        tube=prefix+'bushing'+str(idx);other.pop(tube)
        q=along(math.hypot(76,111)+6,145.1,s*6,923.8,3.2).fuse(along(145.1,171.1,s*6,923.8,4.6))
        checks.append(inspect('sleeve_sweep',rz(q,base),other,tube))
write('fit','stage id travel_mm dy_mm dz_mm tilt_deg pool near clashes obstruction_and_mm3',checks)
print('conflicts',[c[-1]for c in checks if c[-2]],flush=True)
