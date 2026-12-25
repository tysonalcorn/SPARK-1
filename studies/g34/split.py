"""Volume-conserving output-envelope sectors for collision screening only."""
from model import S,E,W,save,extent,single,collision,np,cq

# Nominal radial splits between concentric output and case screw circles.
seams=[("S",S,32.,-295.5),("E",E,27.,-302.),("W",W,20.625,-295.5)]


def split(parts):
    extra, rows = {}, []
    for name,(x,z),radius,end in seams:
        target=f"G28_{name}_gauge"
        q=parts[target]
        y=extent(q)[1]
        ring=cq.Solid.makeCylinder(radius,end-y+1,(x,y-1,z),(0,1,0))
        shell=single(q.cut(ring))
        rotating=single(q.intersect(ring))
        assert abs(shell.Volume(1e-7)+rotating.Volume(1e-7)-q.Volume(1e-7))<.001
        outer,inner=[],[]
        for k in parts:
            if k.startswith((f"G28_{name}_out",f"G28_{name}_case")):
                p=extent(parts[k])
                mid=(p[:3]+p[3:])/2
                half=(p[3]-p[0])/2
                axis=np.hypot(mid[0]-x,mid[2]-z)
                if "_out" in k:
                    inner.append(radius-axis-half)
                    assert end-p[4]>.99 and collision(shell,parts[k])<1.e-5
                else:
                    outer.append(axis-half-radius)
                    assert collision(rotating,parts[k])<1.e-5
        assert min(inner+outer)>.62
        rows.append(dict(id=target,axis_x=x,axis_z=z,split_r=radius,start_y=round(y,4),end_y=end,
                         mouth_mm3=round(rotating.Volume(1e-7),5),housing_mm3=round(shell.Volume(1e-7),5),
                         output_clear=round(min(inner),4),case_clear=round(min(outer),4),
                         output_count=len(inner),housing_count=len(outer)))
        extra[target]=shell
        extra[f"{target}_moving"]=rotating
    return extra,rows
