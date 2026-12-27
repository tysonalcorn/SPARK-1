# SPDX-License-Identifier: MIT
"""Static logic coverage, offline records only. No device or signal interface."""
import csv,sys
from collections import Counter
from pathlib import Path

def rows(name):
    with (Path(sys.argv[1])/'tables'/(name+'.csv')).open(newline='') as f:
        return list(csv.DictReader(f))

wiring=rows('labels')
ids={r['tag'] for r in wiring}
assert len(ids)==len(wiring)==50 and all(r['cut_release']==r['release']=='0' for r in wiring)
assert {'VKEY','HKEY','XKEY','H0','X1','X2','H1','H2','H3','H4','V1','V2','V3','V4','V5'} <= ids
print("50 distinct endpoint labels, separate V/H/X request annotations. No harness release.")
seen=set()
bad=Counter()
toggles=Counter()
for r in rows('separation'):
    cable,host,consent,v,h,x,healthy=values=tuple(int(r[k])for k in
                                               'cable workstation_on consent V H X monitor'.split())
    key,fault=r['key'],r['fault']
    assert key in ('assist','exchange','off','run')
    assert fault in ('none','no VBUS','A stuck in run','B stuck in run','both proofs stuck')
    assert set(values)<={0,1}
    seen.add((key,fault,values))
    # Derive independently from physical occupancy, not a computed drive bit.
    allow_assist = bool(key=='assist' and host and consent and healthy and cable and fault=='none')
    hazard = bool(key=='run' and healthy and cable and not host and fault=='both proofs stuck')
    motor = (key=='run' and healthy and not cable) or hazard
    actual=tuple(int(r[k])for k in 'drive_permission display input_permission export_permission unsafe_cable'.split())
    assert (motor,v*allow_assist,h*allow_assist,x*allow_assist,hazard)==actual
    if hazard:bad[fault,host]+=1
    if allow_assist:toggles[v,h,x]+=1
assert len(seen)==len(rows('separation'))==2560 and set(toggles.values())=={1} and len(toggles)==8
assert bad==Counter({('both proofs stuck',0):16})
print("2560 unique rows. All eight permission subsets covered. 16 tethered run grants with both proofs false and workstation off.")
print("These 16 vary only operator-level flags. They describe one common cause. No independent physical stop evidence.")
# The same input tuple can occur before or after loss of verification.
# If command switches remain asserted, a memoryless model cannot require
# a fresh request after a dropout even when the electrical state is restored.
def grants(healthy):
    a=[r for r in rows('separation')if r['key']=='assist' and r['fault']=='none'
       and all(int(r[k])for k in 'workstation_on cable consent V H X'.split()) and int(r['monitor'])==healthy]
    r,=a
    return ''.join(r[k]for k in 'display input_permission export_permission'.split())
assert [grants(b) for b in (1,0,1)]==['111','000','111']
print("Hypothetical unchanged requests through monitor loss and return give 111, 000, 111 by table lookup.")
print("No fresh-edge reset or continuity of physical isolation follows. Keep every link open.")

