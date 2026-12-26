"""S51 detached station and K51. From report run python3 bench.py [S51 study root]."""
from pathlib import Path
from math import hypot, sin, cos, tan, radians
import csv, sys
root = Path(sys.argv[1] if len(sys.argv)>1 else '../S51/studies/s51')
def read(name):
    with (root/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))
def check(x,y): assert abs(float(x)-float(y))<1e-6

h={r['id']:r for r in read('stage/hardware')}
parts=[r for r in h.values() if r['accounting'] in ('bench','coupon')]
m=sum(float(r['kg']) for r in parts)
assert len(parts)==68
print(f"First station {len(parts)} bodies, {m:.6f} kg incl plate {float(h['plate51']['kg']):.6f} kg.")
a=max((r for r in read('stage/anchor') if r['case']=='coupon'),key=lambda r:float(r['one_M6_pull_N']))
w=1.92*9.81
moment=w*(2*hypot(106,96)+hypot(60,60))
pull=2*w+moment*hypot(1/392,1/210)
check(pull,a['one_M6_pull_N'])
r=next(r for r in read('stage/loads') if (r['variant'],r['lateral_g'],r['side_rail_absent'])==('coupon','1','1'))
tie=.51*9.81*((2*96+4)/50.5+(2*104+4)/187)
lat=.51*9.81*392**3/(48*68900*(25.25*4.55**3/12))
check(tie,r['seat_pull_N'])
check(lat,r['lateral_mm'])
print(f"Corner-loss M6 proxy {pull:.3f} N. Separate side-rail loss M4 {tie:.3f} N, rail lateral {lat:.3f} mm.")

def width(name):return float(h[name]['y1'])-float(h[name]['y0'])
slack=(9.95-width('rail0'))/2
land=(width('rail0')-width('D400'))/2
def budget(extra):
    # Worst relative error at a corner, saddle bias toward the existing error.
    a=radians(.05)
    swing=50.5*sin(a)+93.5*(1-cos(a))
    cross=93.5*sin(a)-50.5*(1-cos(a))
    return .4-.08-29.4*tan(radians(.1))-hypot(.05+swing,.05+cross+extra)
print(f"Corner reserve {budget(0):.4f} mm. With separate saddle shift {slack:.4f} mm: {budget(slack):.4f} mm. Washer land {land:.4f} mm.")
tools=read('stage/tool')
assert len(tools)==112 and not any(r['hits'] for r in tools if r['when']=='staged')
blocked=[r for r in tools if r['when']=='closed' and r['hits']]
assert len(blocked)==14 and {r['screw'] for r in blocked if r['group']!='face'}=={'K400','K401'}

regs=read('skin/registration')
fail=[0,0]
for r in regs:
    u,d,a,t=[float(r[k]) for k in ('undersize_mm','X_shift_mm','yawY_deg','temperature_step_K')]
    radius=(.7-u)/2
    offset=hypot(d+69*sin(radians(a)),69*50e-6*t)
    check(radius-offset,r['margin_mm'])
    for i in (0,1):fail[i]+=offset>(1+i)*radius
pts=[r for r in read('skin/stages') if r['stage']=='S51']
assert len(pts)==25 and not any(int(r['hits']) for r in pts)
k=next(r for r in read('skin/plates') if r['id']=='K51')
print(f"14 blocked late. K51 {float(k['sizeX']):.1f} x {float(k['sizeY']):.1f} x {float(k['sizeZ']):.1f} mm. Fixed-first vs free-pair misses {fail} of {len(regs)}.")
print(f"U51 nominal comparisons {sum(int(r['comparisons']) for r in pts)} at {len(pts)} offsets. No physical release.")
