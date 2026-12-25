"""Power and timing sensitivity. Arithmetic only. No controller or hardware access."""
from pathlib import Path
import csv
from math import sqrt,hypot
from itertools import product
here=Path(__file__).resolve().parent
members=list(csv.DictReader((here.parent/'native/members.csv').open()))
count=lambda k:sum(r['id'].startswith(k) for r in members)
iris,halo=count('H9_GV_led_'),count('H9_Halo_LED_')
assert (iris,halo)==(56,24)
# Pi USB-C envelope includes its USB bus loads. Lighting and motion are separate.
# Scenario arrays: all in A, iris / halo / both gaze / both mast / pitch at 12V.
cases={'expression':(.40,.25,.50,.70,.90),
       'protected_bounds':(.65,.45,.80,1.20,1.50),
       'bound_plus10pct':(.65,.45,.80,1.20,1.50),
       'lost_limits':(iris*.037,halo*.060,2*.70,2*1.0,2.70)}
def emit(name,rows):
    with (here/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
rows=[]
for case,V,R,eta in product(cases,[18,20,24,28],[.05,.15],[.85,.90]):
    d,h,g,m,p=cases[case]
    k=1.1 if case=='bound_plus10pct' else 1
    low=(3.0+.25+d+h+g+m)*k
    output=5*low+12*p*k
    watts=output/eta
    amps=2*watts/(V+sqrt(V*V-4*R*watts))
    rows.append(dict(case=case,source_V=V,path_ohm=R,efficiency=eta,
                     low5_A=round(low,4),pitch12_A=round(p*k,4),output_W=round(output,4),
                     input_A=round(amps,5),delta_to_4A=round(4-amps,5),
                     terminal_V=round(V-R*amps,5),line_loss_W=round(R*amps**2,5),
                     converter_loss_W=round(watts-output,5)))
emit('power.csv',rows)
for r in rows:
    if r['path_ohm']==.15 and r['efficiency']==.85 and r['source_V'] in (18,20,24):
        print(r['case'],r['source_V'],r['input_A'],r['delta_to_4A'],r['converter_loss_W'])
for d in (188,298,hypot(188,298)):
    print('baseline mm, delay samples at 48 kHz, single-tone half-wavelength Hz',
          d,d*48/343,343000/(2*d))
