"""Run python3 -B power/check.py in the R47 review root. Digital reserve screens only."""
from pathlib import Path
from math import sqrt
import csv,io,zipfile,hashlib
raw=Path("inputs/SPARK-1-EE43-review.zip").read_bytes()
assert hashlib.sha256(raw).hexdigest()=="ff3777b0500dd7bb2b40d995f6ae8af771b0be5f62dca42b52302f97fc488cce"
z=zipfile.ZipFile(io.BytesIO(raw))
def rows(n):
    return list(csv.DictReader(io.StringIO(z.read("hardware/electrical/ee43/results/"+n+".csv").decode())))
def same(a,b):
    assert abs(a-float(b))<.00002,(a,b)

# Group stress exposures by function, preserving all restart, return and transfer time.
def leg(count,stage=0,revisits=6,delay=True):
    rooms=24//count
    rides=3 if count==1 else 2 if count==2 or stage else 0
    visits=rooms+revisits
    export=1.15*(848*480*4*15+160000+20000)*(24*210+6*180)/60e6
    active=60*rooms+36*visits+180*rides+480+480*(count>1)
    quiet=300+120*(stage>0)+10*visits+60*rooms+820*rides+1800*delay+300
    reloads=3*visits+7*rides+2*(count>1)
    w=132.722353/.90+20
    # Output watts, seconds, OEM active flag.
    return [(170,180,1),(w,active,1),(w,quiet,0),(w+20/.9,150*rooms+180*revisits,1),
            (w+14/.9+117.888589,2*visits*(30+4726.852/60)+100*rides,1),
            (240,30*reloads,1),(80,120+export*(stage==count-1),0)]
def duration(q):
    return sum(t for _,t,_ in q)/3600,sum(t*a for _,t,a in q)/3600
def rail(q):
    return sum(t*w for w,t,_ in q)/3600
# Solve loaded voltage by the larger-voltage root. Include conversion, auxiliary and I^2 R losses.
def estimate(q,R=.35,drop=1,aux=0,frac=0,eff=.9,offset=0):
    wh=0
    worst=42
    peak_loss=0
    for w,t,_ in q:
        p=(w+offset)*(1+frac*(1/eff-1))+aux
        v=(42-drop+sqrt((42-drop)**2-4*R*p))/2
        i=p/v
        source=p+i*drop+i*i*R
        wh+=source*t/3600
        worst=min(v,worst)
        peak_loss=max(peak_loss,source-w-offset)
    return wh,worst,peak_loss
stress=leg(1)
for rec in rows("totals"):
    key=rec["profile"]
    q=[(float(r["rail_W"]),float(r["seconds"]),int(r["base_active"]))for r in rows("phase") if r["profile"]==key]
    if key=="stress":
        same(rail(q),rail(stress))
        q=stress
    h,a=duration(q)
    direct=estimate(q)[0]
    reg=estimate(q,frac=1)[0]
    for got,col in [(h,"h"),(a,"base_active"),(rail(q),"rail_Wh"),(direct,"bypass_Wh")]:
        same(got,rec[col])
    same(reg,sum(float(r["source_Wh"]) for r in rows("phase")if r["profile"]==key))
    print(f"{key} {h*60:.4f} min, active {a:.5f} h, output {rail(q):.3f}, direct {direct:.3f}, regulated {reg:.3f} Wh")
cases={"target":(.15,.2,1,0),"inherited":(.35,1,0,0),"regulated":(.35,1,0,1)}
for case,param in cases.items():
    e,v,loss=estimate(stress,*param)
    rec=next(r for r in rows("hermes-thermal") if r["case"]==case and r["pack"]=="B60")
    same(1728-e,rec["full_margin_Wh"])
    same(v,rec["bus_min_V"])
    same(loss,rec["peak_path_loss_W"])
    terminal=v+param[1]
    print(f"{case} {e:.3f} Wh, margin {1728-e:+.3f}, min bus {v:.3f} V, terminal if all R internal {terminal:.3f} V, peak loss {loss:.2f} W")
for ref in [2880,2815]:
    for factor in [.75,.70]:
        cap=ref*factor*.80
        margin=cap-estimate(stress,*cases["target"])[0]
        lo,hi=0,1
        for _ in range(40):
            mid=(lo+hi)/2
            if estimate(stress,.15,.2,1,mid)[0]<=cap:lo=mid
            else:hi=mid
        print(f"{ref} Wh, {factor:.0%} usable, direct target margin {margin:+.3f} Wh, max share through 90% converter {lo:.2%}" if margin>=0 else f"{ref} Wh, {factor:.0%} usable, direct target misses by {-margin:.3f} Wh even without extra conversion")
print(f"Target path +12 W throughout leaves {1728-estimate(stress,*cases['target'],offset=12)[0]:.3f} Wh")
print(f"Restricted 240 W via 90% regulator draws {240/.9/24:.3f} A at 24 V, {240/.9/48:.3f} A at 48 V")
def show(q):
    h,a=duration(q)
    for base,wh,busy,idle in [("Apollo",24*29.4,45,25),("Hermes",44.8*29.4,62,32)]:
        steady=wh*.6-a*busy-(h-a)*idle
        adverse=steady-.5*a*busy-10*h
        print(f"{h*60:.3f} min {base} baseline {steady:+.3f}, adverse {adverse:+.3f} Wh. Adverse at 65% usable {adverse-.08*wh:+.3f} Wh")
show(stress)
for case,param in cases.items():
    margins=[]
    for rec in rows("hermes-split"):
        if rec["case"]!=case:continue
        rev=int(rec["first_revisits"])
        wait=int(rec["first_delay"])
        one=leg(2,0,rev,wait)
        two=leg(2,1,6-rev,1-wait)
        m=1152-max(estimate(x,*param)[0] for x in [one,two])
        same(m,rec["upper_margin_Wh"])
        margins.append(m)
    assert len(margins)==14
    print(f"{case} two fresh N40, energy only {sum(m>=0 for m in margins)}/14, worst {min(margins):+.3f} Wh")
show(one+two)
margins=[]
for rec in rows("attended"):
    if rec["pack"]!="N40":continue
    trips=[leg(3,j-1,int(rec["revisit"+str(j)]),j==int(rec["long_hold_floor"])) for j in range(1,4)]
    m=1152-max(estimate(q,*cases["regulated"])[0]for q in trips)
    same(m,rec["worst_leg_margin"])
    margins.append(m)
assert len(margins)==84
print(f"Regulated three fresh N40, energy only {sum(m>=0 for m in margins)}/84, worst {min(margins):+.3f} Wh")
show(sum(trips,[]))
h,a=duration(sum(trips,[]))
m=44.8*29.4*.60-a*93-(h-a)*32-10*h
print(f"Hermes three outings at 75% usable, total extra dwell at 42 W {60*m/42:.2f} min, after 2 x 20 min dwell {m-42*40/60:+.3f} Wh")
b=next(r for r in rows("hermes-carry") if r["pack"]=="B60" and float(r["case_center_mm"])==460 and float(r["remove_at_940_kg"])==3.5 and float(r["carried_at_930_kg"])==.5 and float(r["other_kg"])==10)
# Cross-checked G43 hermes.csv data from the L21, B60, Z460, 10 kg, carried 0.5 kg, no control mass increment row.
cee=next(r for r in rows("l21-hermes") if r["pack"]=="B60" and float(r["pack_z_mm"])==460 and float(r["load_kg"])==.5 and float(r["other_kg"])==10 and not float(r["incremental_control_kg"]))
new_mass=float(cee["gross_kg"])
new_high=float(cee["upper_moment_high_kgm"])
print(f"L21 staged gross delta vs hypothetical -3.5 kg reduction {new_mass-float(b['gross_kg']):+.3f} kg. Z300 needs base CG <= {300-1000*new_high/60:.3f} mm vs {float(b['base_z_ceiling_mm']):.3f} mm.")
print("Model comparisons only. No physical release.")

