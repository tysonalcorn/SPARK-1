# SPDX-License-Identifier: MIT
"""Local source allocations and cable sensitivity in W, V and A. No power approval."""
import csv,sys
from pathlib import Path
from math import sqrt
from collections import Counter
def read(name):
    with (Path(sys.argv[1])/'tables'/(name+'.csv')).open(newline='') as f:
        return list(csv.DictReader(f))
def numbers(row,s):
    return [float(row[k]) for k in s.split()]
def check(value,record,eps=0.00001):
    assert abs(value-record)<eps,(value,record)
for row in read('pd'):
    bus,board,disk,power,margin,left=numbers(row,'usbA piW ssdW PD_W usb_margin_A PD_reserveW')
    check(power-5.1*bus-board-disk,left)
    check(margin,1.6-bus)
    print(f"{row['case']} PD {left:+.3f} W, USB {margin:+.2f} A, separate video minimum {row['separate_video_W_min']} W")
bad=[]
for r in read('camera'):
    source,loop,current,end,p,n=numbers(r,'source loop amps receive lossW margin_to_475')
    check(source-current*loop,end)
    check(loop*current**2,p)
    check(end-4.75,n)
    if n<0:bad.append(end)
print(f"Camera below 4.75 V screen in {len(bad)}/18 rows, lowest {min(bad):.4f} V. 5 V across 0.913 ohm allows up to {0.25/.913:.3f} A.")
def constant(s,L,p):
    return 2*p/(s+sqrt(s*s-4*L*p))
counts=Counter()
for r in read('cold'):
    v,L,cap,p,a,local=numbers(r,'openV R capW watts avg_current received')
    check(cap,(v-41.5)*41.5/L,.0001)
    check(a,constant(v,L,p))
    check(local,v-L*a)
    assert int(r['within_screen'])==int(local>=41.5)
    counts[p]+=local>=41.5
    if r['time']=='30' and r['T']=='0' and r['contact']=='paired' and p==456.229:
        print(f"0 deg C paired, 30 s. {p:.3f} W against {cap:.3f} W at 41.5 V. Bus {local:.4f} V.")
for p,k in sorted(counts.items()):print(f"{p:.3f} W stays within source floor in {k}/12 comparisons")
peak=0
for r in read('link'):
    s,L,e,p,a,v,w,c,k=numbers(r,'V loop eff rail_W A local_V loss_wire loss_converter pair_contactW40mOhm')
    check(a,constant(s,L,p/e))
    check(p+w+c,s*a)
    check(k,a*a*.08)
    check(v,s-L*a)
    if r['pair']=='motion':peak=max(a,peak)
print(f"Peak modeled motion pair {peak:.3f} A, two 40 milliohm contacts {peak**2*.08:.3f} W. No installed thermal limit verified.")
for r,mb in zip(read('streams'),[1280*720*30*40/1e6,60,1920*1080*60*16/1e6],strict=True):
    check(mb,float(r['payload_Mbps']))
    check(mb*469.37856*60/8000,float(r['GB_469min']))
    check(mb*10800/8000,float(r['GB_3h']))
print(f"RGB-D plus compressed eye if both continuous {1165.92*469.37856*60/8000:.2f} GB before overhead. No Assist stream counted.")

