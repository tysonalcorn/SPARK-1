# SPDX-License-Identifier: MIT
"""Offline L44 step-brake and pulse-energy replay. No device interaction."""
import csv
from math import ceil, degrees, isclose, log, pi, sqrt
from pathlib import Path
import sys


def table(stem, n):
    with (Path(sys.argv[1])/(stem+'44.csv')).open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    assert len(rows)==n and all(r['release']=='0' for r in rows)
    return rows


def check(actual, saved):
    if not isclose(actual,float(saved),abs_tol=1e-7,rel_tol=1e-8):
        raise ValueError((actual,saved))


def stop(row, lag=None, brake=None):
    # Integrate each torque pulse independently. With one-sided forcing
    # and nonincreasing torque, impulse balance gives the first rest time.
    J,rpm,assist,Q,tq,D,td = [float(row[k]) for k in
                             ('J','rpm','external','pulse','ms','drive','cut_ms')]
    lag = float(row['lag_ms'])/1000 if lag is None else lag
    brake = float(row['step_Nm']) if brake is None else brake
    res = brake-assist-(D if td<0 else 0)
    if res<=0:
        return res,None
    w = rpm*pi/30
    tq,td = tq/1000, td/1000 if td>=0 else float('inf')
    lo,hi = lag,10.
    for _ in range(60):
        t = (lo+hi)/2
        if J*w+assist*t+Q*min(tq,t)+D*min(td,t)>brake*(t-lag):
            lo=t
        else:
            hi=t
    if hi==10.:
        return res,None

    def theta(t):
        def kernel(u):
            return min(u,t)*(t-.5*min(u,t))
        return w*t+(.5*assist*t*t+Q*kernel(tq)+D*kernel(td)-.5*brake*(t-lag)**2)/J

    a = theta(hi)
    return res,(degrees(a),hi*1000,brake*(a-theta(lag)))


def passes(row, **kw):
    ans = stop(row,**kw)[1]
    return ans is not None and ans[0]<=9   # L44 reserves one degree for lost travel


def threshold(test,lower,upper):
    for _ in range(45):
        mid = (lower+upper)/2
        if test(mid):
            upper=mid
        else:
            lower=mid
    return upper


cases = table('stops',2916)
absent=ok=0
late=[]
for row in cases:
    margin,r = stop(row)
    check(margin,row['static_margin'])
    if r is None:
        absent+=1
        if margin>0:
            # Terminal impulse, all finite pulse durations already over.
            t = (float(row['J'])*float(row['rpm'])*pi/30 +
                 (float(row['drive'])*max(0,float(row['cut_ms']))+
                  float(row['pulse'])*float(row['ms'])+
                  float(row['step_Nm'])*float(row['lag_ms']))/1000)/margin
            assert t>=10
            late.append(t)
        assert all(row[k]=='' for k in ('travel','time','work_J','screen_deg'))
    else:
        for x,k in zip(r,('travel','time','work_J')):
            check(x,row[k])
        check(1+r[0],row['screen_deg'])
    passed = r is not None and r[0]<=9
    ok+=passed
    assert int(row['within'])==int(passed)
print(f'Checks {len(cases)}, within modeled screen {ok}, no rest by 10 s {absent}')
print(f'Of those, {absent-len(late)} have no positive holding margin and {len(late)} stop after {min(late):.3f} to {max(late):.3f} s')
for event,path in [('off3','jamB'),('push100','break'),('legacy','break')]:
    row,=[r for r in cases if (r['size'],r['state'],r['case'],r['event'],r['path'])
          ==('70','hot','base',event,path)]
    limit = (f"{1000*threshold(lambda x:not passes(row,lag=x),0.,.3):.3f} ms"
             if passes(row,lag=0) else 'no delay passes')
    need = threshold(lambda b:passes(row,brake=b),0.,100.)
    angle = row['screen_deg']
    print(f"70 hot {event} {path}: {round(float(angle),3) if angle else 'no rest'}"
          f", onset limit {limit}, ideal torque at {row['lag_ms']} ms {need:.3f} Nm")

pulses = table('pulse',160)
for row in pulses:
    # Use the study's input power, ESR and capacity hypotheses. No
    # concurrent recharging credit through the pickup pulse.
    size,case = row['size'],row['case']
    N,C,t,P,H = (float(row[k]) for k in ('N','cap_F','ms','pk_W','hold_W'))
    t /= 1000
    eta,esr = {'room':(.90,.05),'corner':(.85,.10),'logic':(.85,.10),'winter':(.80,.15)}[case]
    current = P/(27*eta)
    need = (27+esr*current)*current*t
    usable = C*(33**2-(27+esr*current)**2)/2
    net = 12*.88-H/eta
    for x,k in [(need,'need_J'),(usable,'usable_J'),(usable-need,'margin_J'),
                (net,'charger_net_W'),(ceil(N*need/usable),'min_cans')]:
        check(x,row[k])
    if size=='70' and N==4 and case=='corner' and row['factor']=='1.2':
        print(f'Four capacitors, 120 ms corner margin {usable-need:.3f} J')
    if size=='70' and N==6 and case in ('corner','winter') and row['factor']=='1.2':
        min_period = t+need/net if net>0 else float('inf')
        print(f'{case} pickup {need:.3f} J, spare {usable-need:.3f} J, net {net:.3f} W,'
              f' minimum cycle while holding {min_period:.3f} s')
        if case=='corner':
            print(f'10 s cycle deficit {need-net*(10-t):.3f} J,'
                  f' full pulses before shortfall {1+int((usable-need)/(need-net*(10-t)))}')
            # Optional, permanently connected bleed sensitivity.
            # dE/dt = net - 2E/(R*C). Ignore the bleed during pickup.
            for R in (1000,2200):
                end = net-33**2/R
                dt = t+R*C/2*log(1+2*need/(R*C*end)) if end>0 else float('inf')
                print(f'{R} ohm continuous bleed: equilibrium {sqrt(net*R):.2f} V'
                      f' before regulation, minimum 33 V cycle {dt:.3f} s')
print(f'Pulse rows replayed {len(pulses)}. Digital comparison only.')
