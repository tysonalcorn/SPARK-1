"""Space and access study only. Retain S30 except the 12 G30 carrier bodies."""
from shared import *
kept={k:v for k,v in donor().items() if not k.startswith('G30_')}
assert len(kept)==2021
boxes={k:txtb(ref[k])for k in kept}
parts={}
for s in (1,-1):
    for label,x1,x2,y1,y2,z1,z2 in [
        ('upper',-81,81,135,143,144,225),
        ('lower',-60,54,135,143,110,144),
        ('bridge',-60,53,143,206,110,139),
        ('aft_gusset',-59,-52,143,206,32,110),
        ('fore_gusset',37,53,143,206,32,110)]:
        parts[side(s,label)]=orient(box(x1,x2,y1,y2,z1,z2),s)
rows=[]
def gauge(name,shape,category,test_space=False):
    bb=bounds(shape)
    hits=[];n=0
    for k,v in kept.items():
        if gap(bb,boxes[k])>.0001:continue
        n+=1
        vol=overlap(shape,v)
        if vol>.001:hits.append((k,vol))
    if test_space:
        for k,v in parts.items():
            if gap(bb,bounds(v))>.0001:continue
            n+=1
            vol=overlap(shape,v)
            if vol>.001:hits.append((k,vol))
    rows.append(dict(probe=name,category=category,bounds_mm=fmt(bb),pairs=n,hit_count=len(hits),
                     hit_ids=' '.join(k for k,v in hits),volume_sum_mm3=round(sum(v for k,v in hits),4)))
for k,v in parts.items():gauge(k,v,'empty_space')
for s in (1,-1):
    for x in (-45,29):
        for z in (48,93):
            gauge(side(s,f'motor_{x}_{z}'),orient(bar(x,z,98,190,6),s),'tool_and_gussets',True)
    # Straight tool cylinders. No socket extension, hose or handle credit.
    for x in (-51,43):
        for z in (122,138,151,161):
            for diameter in (16,27):
                gauge(side(s,f'outer_{x}_{z}_{diameter}'),orient(bar(x,z,98,300,diameter/2),s),'outer_tool')
        for label,hw,a,b,lo,hi in [('stem',12,98,126,0,134),('bit',8,125,131,0,130),('engage',8,131,135,114,130)]:
            gauge(side(s,f'offset_{x}_{label}'),orient(box(x-hw,x+hw,a,b,lo,hi),s),'offset_space')
    for x in (52,66,-68,-82):
        gauge(side(s,f'under_{x}'),cq.Solid.makeCylinder(8,149,(x,s*118,0)),'underside_tool')
        gauge(side(s,f'seat_{x}'),cq.Solid.makeCylinder(6,21,(x,s*118,149)),'existing_material')
out('corridors',rows)
print(len(parts),'empty-space boxes',len(rows),'tests',sum(r['pairs']for r in rows),'pairs')
print([(r['probe'],r['hit_ids'])for r in rows if r['hit_ids'] and r['category']=='empty_space'])
