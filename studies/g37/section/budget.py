"""G37 relative alignment budget, millimetres and newtons."""
import csv,sys
from pathlib import Path
out=Path(sys.argv[1])
cap="cap" in sys.argv[2:]
if cap:out=out/"g37"
def read(name):
    return list(csv.DictReader((out/(name+'.csv')).read_text().splitlines()))
def save(name,rows):
    with (out/(name+".csv")).open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
        w.writeheader()
        for row in rows:
            w.writerow({k:round(v,10) if isinstance(v,float) else v for k,v in row.items()})

root=read("elasticity")
assert len(root)==6 and root[-1]["bore"]=="enlarged" and float(root[-1]["h_mm"])==2.5
sole=read("sole")
matched=read("matched")
delta=[]
for s,r in zip(sole,matched,strict=True):
    assert s["h_mm"]==r["h_mm"]
    delta.append(dict(mesh_mm=s["h_mm"],extra_mm_kN=float(s["F1000_mm"])-float(r["F1000_mm"]),
                      added_sag_mm=float(s["dead_mm"])-float(r["dead_mm"]),release=0))
save("foot_effect",delta)
factor=1.e-3*(float(root[-1]["F1000_mm"])+max(row["extra_mm_kN"] for row in delta))
dead=float(root[-1]["dead_mm"])+max(row["added_sag_mm"] for row in delta)
assert 0<factor*1000<.29
# Add absolute moments of the complete 2.4305 kg channel at its own CAD
# centroid, guarding against reliance on beneficial counter-moments.
old=2.4305077*9.80665
new=100947*2.7e-6*9.80665*cap
weight=old+new
items=[]
for label,f in [("3g",7.1*3*9.80665),("shock_proxy",1000)]:
    for allowance in (0,.01,.02,.05,.10):
        margin=.30-allowance-dead-f*factor
        V=f+weight
        My=f*231+old*abs(379.18071-313)+new*abs(197.5-313)
        Mx=f*32+old*abs(99.96032-119)+new*abs(91.5-119)
        items.append(dict(case=label,load_N=f,sag_mm=dead,shoe_mm=f*factor,extra_loss_mm=allowance,
                          remaining_mm=margin,vertical_N=V,abs_pitch_Nm=My*.001,abs_roll_Nm=Mx*.001,
                          kz_alone_N_mm=V/margin if margin>0 else "",
                          pitch_alone_mrad=1000*margin/231 if margin>0 else "",
                          ky_alone_Nm_rad=My*.001*231/margin if margin>0 else "",
                          roll_alone_mrad=1000*margin/32 if margin>0 else "",
                          kx_alone_Nm_rad=Mx*.001*32/margin if margin>0 else "",
                          release=0))
save("alignment",items)
print(items[0],items[5])

