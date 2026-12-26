"""R46. Run python3 -B power/check.py from the review root. Offline, no hardware access."""
import csv, hashlib, io, math, zipfile
from pathlib import Path

def archive(name, key):
    data = Path("inputs/SPARK-1-"+name+".zip").read_bytes()
    assert hashlib.sha256(data).hexdigest() == key
    return zipfile.ZipFile(io.BytesIO(data))

def rows(z, member):
    return list(csv.DictReader(io.StringIO(z.read(member+".csv").decode())))

ee = archive("EE42-review","37cb1b9b12420a995cb400ea2a522e9114ff5bc767fb36fd2f67aa19cf8d4a8a")
g = archive("G42-frozen","1e492d9f4a2bb7ecded0f22fd6a6378bd213953f1cfb4bf8844682251a66c789")
neck = archive("L20-review","0de991e3a5cac46e53a57416b94554a4f6b4e0521c21e22ebd2f90ce52ba5878")
def table(n):
    return rows(ee, "hardware/electrical/ee42/data/"+n)

for name in ("compare","traction","stop-demand"):
    digest = hashlib.sha256(g.read("studies/g42/results/"+name+".csv")).hexdigest()
    assert digest in ee.read("hardware/electrical/ee42/g42check.py").decode()
gauge = next(r for r in rows(g, "studies/g42/results/budget") if
             r["gross"]=="110" and r["head"]=="5.5" and r["N60_high_board"]=="16.6")
mass = sum(float(r["g"]) for r in rows(neck, "all-mass") if not r["role"].startswith("bench"))/1000
print("Frozen G42 comparison, traction and stop-demand digests match EE42. L20 above receiver kg", round(mass,6))
for model in ["N40","N50","N60"]:
    m = next(r for r in table("mass") if r["base"]=="MP400" and r["pack"]==model)
    rest = 110 - float(gauge["base"]) - float(gauge["plate_and_screws"]) - mass - float(m["pack_kg"])
    print(f'{model} remaining to 110 kg with gauge and actual neck {rest:.3f} kg. Width residual vs 230 mm {m["post_width_margin_mm"]} mm')

# Aggregate event durations independently by physical function rather than row position.
def load(profile, k=None, wait=True, last=True):
    # k is revisits this leg, None means uninterrupted
    split = k is not None
    rooms, rides, rev = (12,2,k) if split else (24,3,6)
    visits = rooms+rev
    movement = (150*rooms+180*rev)*(1 if profile=="high" else .4)
    doors = 2*visits
    dcross = doors*4726.852/60
    total_roll = 60*rooms + 18*doors + movement + 180*rides + 480 + 480*split + dcross
    wait_sec = 300 + 120*(split and last) + 5*doors + 60*rooms + 820*rides + 1800*wait + 300
    contact = 30*doors + (40+60)*rides
    reboots = 3*visits+7*rides+2*split
    exp = (848*480*4*15+160000+20000)*1.15*(24*210+6*180)/60e6
    u = (132.722353 if profile=="high" else 71.131765)/.9+10
    return [
        ("moving", total_roll-dcross-movement, u),
        ("rolling scan", movement, u),
        ("passing door", dcross, u),
        ("idle", wait_sec, u),
        ("contact", contact, u+14/.9+117.888589),
        ("stationary", 150*rooms+180*rev-movement, u+20/.9),
        ("restart", reboots*30, 230),
        ("start", 180, 160),
        ("export and stop", exp*last+120, 70)]

def calc(events, extra=0, scan=0, fraction=0, resistance=.35, moving_extra=0):
    # Source power = terminal consumption plus series and resistive losses.
    energy, minimum = 0, 42
    for key,sec,w in events:
        if not sec:
            continue
        if key=="rolling scan" and scan:
            w += 20/.9
        if key in ("moving","rolling scan","passing door"):
            w += moving_extra
        f = fraction if key=="passing door" else 0
        for time,P in [(sec*(1-f),w+extra),(sec*f,w+extra+14/.9+117.888589)]:
            if time:
                v = (41+math.sqrt(41**2-4*P*resistance))/2
                i = P/v
                energy += (P+i+resistance*i*i)*time/3600
                minimum = min(minimum,v)
    return energy,minimum

def legs(profile, first_revisits, first_wait):
    return [load(profile,first_revisits,first_wait,False),load(profile,6-first_revisits,not first_wait,True)]

for profile in ("combined","high"):
    evt=load(profile)
    t = sum(r[1] for r in evt)/3600
    active = sum(r[1] for r in evt if r[0] not in ("idle","stationary","export and stop"))/3600
    energy,voltage = calc(evt)
    assert abs(sum(float(r["Wh"]) for r in table("phase") if r["profile"]==profile)-energy)<.00001
    print(f"{profile} {t*60:.3f} min, payload {energy:.3f} Wh, voltage floor {voltage:.3f} V. MP400 active {active:.4f} h, remaining duty ceiling {(6-active)/(t-active):.4f}, 720 Wh ceiling {720/t:.3f} W")
    for name,cap in [("N30",864),("N40",1152),("N50",1440),("N60",1728)]:
        vals=[]
        for r in table("split"):
            if r["pack"]!=name or r["profile"]!=profile: continue
            a,b=legs(profile,int(r["first_revisits"]),int(r["first_wait"]))
            assert abs(sum(e[1]for e in a+b)/60-534.211892)<.00001
            wh=[calc(x)[0]for x in (a,b)]
            assert all(abs(w-float(r[f"leg{j}_Wh"]))<1e-5 for j,w in enumerate(wh,1))
            vals.append(cap-max(wh))
        assert len(vals)==14
        print(f"{name} uninterrupted {cap-energy:+.3f} Wh, fresh pair {sum(v>=0 for v in vals)}/14 energy only, least margin {min(vals):+.3f} Wh")

o=table("overlap")
for r in o:
    cfg = (float(r["extra_W"]),int(r["moving_scan_uplift"]),float(r["door_fraction"]),float(r["R"]))
    wh, v=calc(load(r["profile"]),*cfg)
    assert abs(wh-float(r["payload_Wh"]))<1e-5 and abs(v-float(r["loaded_V"]))<1e-5
    pairs=[]
    for k in range(7):
        for first in (0,1):
            l=legs(r["profile"],k,first)
            pairs.append((1152-max(calc(e,*cfg)[0]for e in l),k,first))
    assert abs(min(pairs)[0]-float(r["attended_N40_min_margin"]))<1e-5
    assert sum(q[0]>=0 for q in pairs)==int(r["attended_N40_14_cases_ok_energy"])
    if r["profile"]=="high" and cfg[:3]==(10,1,1):
        print(f"High concurrent {cfg[-1]} ohm: {wh:.3f} Wh, {v:.4f} V, N60 margin {1728-wh:+.3f} Wh, N40 worst pair (Wh, first revisits, first hold) {min(pairs)}")
assert len(o)==64
print("Overlap energy+voltage+pair checks",len(o),"40V passes",sum(float(r["loaded_V"])>=40 for r in o))
heavy = load("high")
peak = max(x[2]for x in heavy)+10
print(f"At {peak:.3f} W, 42 V unloaded and 1 V series loss, 40 V needs R <= {40000/peak:.3f} milliohms, or OCV >= {41+.35*peak/40:.3f} V at 0.35 ohm.")
margin=1728-calc(heavy,10,1,1)[0]
for mode in ("continuous","moving"):
    def test(w):
        return 1728-calc(heavy,10+(w if mode=="continuous"else 0),1,1,.35,w if mode=="moving"else 0)[0]
    lo,hi=0.,40.
    for _ in range(45):
        mid=(lo+hi)/2
        if test(mid)>0:lo=mid
        else:hi=mid
    print(f"{mode} unbudgeted power limit {lo:.3f} W. At +12 W, N60 remaining {test(12):+.3f} Wh.")
time_margin=margin*3600/calc([('contact',3600,peak)])[0]
print(f"Additional peak contact consumes N60 margin after {time_margin:.1f} seconds ({time_margin/60:.2f} seconds per crossing). No base energy credit.")
print("All results planning sensitivities only. No physical, electrical, motion or charge approval.")

