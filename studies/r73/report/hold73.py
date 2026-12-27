# SPDX-License-Identifier: MIT
"""L50 power cross-check. Supply the study folder with watts50.csv and ee50.csv.

Model coefficients reconstructed from table ratios. No independent validation
of component data, duty cycle, transient duration or thermal performance.
"""
import csv
import hashlib
import math
import sys
from pathlib import Path


def read(root, name, expected):
    raw = (root / name).read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError(name)
    return list(csv.DictReader(raw.decode('utf-8').splitlines()))


def check(a, b):
    if not math.isclose(float(a), float(b), abs_tol=1e-6, rel_tol=0):
        raise ValueError((a, b))


def run(root):
    power = read(root, 'watts50.csv',
                 '7f4872093442a2952de96652f58dea40635474ca00c5fd521f72933892b3a5d0')
    routes = read(root, 'ee50.csv',
                  'fad8d171655f21d8a475604e925f4ea6b80614e0671ae7ad0150fd851fd27d24')
    check(len(power), 432)
    check(len(routes), 60)
    grid = {}
    for row in power:
        p = {k: float(v) for k, v in row.items()}
        c, v, r, e, n, duty = (p[k] for k in ('C', 'V', 'Rtol', 'eta', 'starts', 'held_fraction'))
        # Copper resistance multiplier, 100 ms of pickup replacing hold
        # per event in a 60 s interval. Additional active load is 0.105 W.
        gain = (v / 24)**2 / (r * (1 + 0.00393 * (c - 20)))
        pickup, hold = 53.4 * gain, 5.9 * gain
        idle = 10.1 + 6.88 / e
        direct = idle + pickup / e
        on = idle + (hold + 0.105) / e
        copper = duty * hold + (pickup - hold) * n / 600
        avg = idle + (copper + 0.105 * duty) / e
        for key, value in zip(('pickupA', 'holdW', 'idle', 'directW', 'onW', 'margin',
                               'avgCu', 'avgBranch'),
                              (pickup / v, hold, idle, direct, on, 25 - on, copper, avg)):
            check(p[key], value)
        if n == 6 and duty == 0.5:
            grid[c, v, r, e] = (direct, on, avg)
    check(len(grid), 108)
    nominal = grid[20, 24, 1, 0.85]
    print('Nominal direct / continuous / half duty (6 starts): %.3f / %.3f / %.3f W' % nominal)
    for name, values in zip(('direct', 'continuous', 'half duty'), zip(*grid.values())):
        print('%s: %.3f to %.3f W; %d/108 exceed 25 W' %
              (name, min(values), max(values), sum(x > 25 for x in values)))
    print('Nominal pickup above 25 W: %.3f W, %.3f J per modeled 100 ms pulse' %
          (nominal[0] - 25, (nominal[0] - 25) / 10))

    # Energy is on separate rails. Bound by removing the entire yaw branch.
    modes = {'bound_remove_yaw': 0, 'idle': 10.1 + 6.88 / 0.85, 'half': nominal[2],
             'continuous': nominal[1], 'cold_high': max(x[1] for x in grid.values())}
    cases = {(r['route'], r['env'], r['mode']): r for r in routes}
    check(len(cases), 60)
    for (route, env, mode), row in cases.items():
        base = cases[route, env, 'bound_remove_yaw']
        check(modes[mode], row['branch'])
        check(row['Dremaining'], base['Dremaining'])
        check(float(row['deltaWh']) - float(base['deltaWh']),
              float(row['hours']) * modes[mode] / 0.85)
    for route in ('mixed3', 'mixed4', 'survey'):
        r = cases[route, 'mild', 'bound_remove_yaw']
        print('Mild %s without yaw: upper %+.2f Wh, propulsion %+.2f Wh' %
              (route, float(r['Uremaining']), float(r['Dremaining'])))
    print('Modeled sensitivity only. A favorable average cannot establish pickup capacity.')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('Usage: python3 -B hold73.py path/to/studies/l50')
    run(Path(sys.argv[1]))
