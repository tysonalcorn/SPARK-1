"""Additional actual installation exclusions. Travel from seat in mm."""
from fit import *
D=unpack('base')|unpack('link')
C={k:q for k,q in D.items()if not k.startswith(('L','QS4','jaw_M','jaw_W'))}
A=[]
def probe(t,k,q,H):
 a=check(k,q,H);A.append(dict(group=t,**a))
for n in range(4):
 tag='upper_jaw_'+str(n);axis=polar(*bb(D[tag])[:2])
 x,y,z=D[tag].Center().toTuple();a=polar(x,y)
 # Continuous rectangular sweep of 100 mm insertion along the true jaw axis with clearance taper omitted.
 for dh in [0,.10,.25,.4,1.,9.]:
    q=rz(box(68.5,200,-11.8,11.8,944.35+dh,954.35+dh),a)
    probe('jaw_cap',tag+'dz'+str(dh),q,{k:v for k,v in C.items()if k!=tag})
 # Attempt full axial lift of the keeper lip past the actual closed caps
for dz in (.33,.36,3,12):
 q=D['keeper_crown'].translate((0,0,dz));probe('lift','closed'+str(dz),q,{k:v for k,v in C.items()if k.startswith('upper_jaw')})
for dz in (0,.1,2,6,18,50,96):
 for k in ['80H_hollow_interface','keeper_crown','wheel_162_blank','load_pilot']:
    pre=('housing_seat','drilled_plate')+tuple(n for n in C if n.startswith('seat_M5'))
    if k!='80H_hollow_interface':pre+=('80H_hollow_interface',)+tuple(n for n in C if n.startswith('lower_jaw'))
    probe('early',k+'dz'+str(dz),D[k].translate((0,0,dz)),{n:v for n,v in C.items()if n in pre})
for dz in (0,2,6,8,9,17,35,72):
 probe('late','keeper'+str(dz),D['keeper_crown'].translate((0,0,dz)),{k:v for k,v in C.items()if k not in ('keeper_crown','load_pilot','wheel_162_blank')and not k.startswith('upper_jaw')})
save('staging',A)
print(len(A))
# Actual 2-D cross cut + simplified bore inset section, ordered contours.
import json
out={}
for k in ['keeper_crown','lower_jaw_3','upper_jaw_3','wheel_162_blank','jaw_M6_3_1']:
 q=rz(D[k],-polar(62,116))
 # Cut at the screw center in the right hand jaw
 p=cq.Workplane('XZ',origin=(0,5.85,0)).newObject([q]).section()
 paths=[]
 for w in p.wires().vals():
    a=w.discretize(400) if hasattr(w,'discretize')else w.sample(380)[0]
    paths.append([[round(v.x,4),round(v.z,4)]for v in a])
 out[k]=paths
Path('jaw-section.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
