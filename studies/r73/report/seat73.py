# SPDX-License-Identifier: MIT
"""Digital G72 right-front seat audit for both the split and uncut options. Run with a G72 results directory.

Only corner.step, corner.csv, joined.step and joined.csv are needed. Coordinates and distances are mm.
The local rigid gauges do not establish fits, forces, loaded service or approval.
"""
import csv
from hashlib import sha256
from math import isclose
from pathlib import Path
import sys

import cadquery as cq


def require(ok, info):
    if not ok:
        raise ValueError(info)


def check(x, expected):
    require(isclose(x, expected, rel_tol=0, abs_tol=1e-5), (x, expected))


def overlap(a, b):
    return sum(s.Volume() for s in a.intersect(b).Solids())


def replay(folder):
    for ext, digest in [
        ('step', 'a14789c78e8d05cacf3053fb728f4a4109fb96c80bcf528f15fe0b55290e2c4d'),
        ('csv', '5a80a9bc8777fee009d6adbbf36c6988dc577e43e2fd42220d13dfefbc8d4c4f'),
    ]:
        require(sha256((folder / ('corner.' + ext)).read_bytes()).hexdigest() == digest, ext)
    with (folder / 'corner.csv').open(newline='', encoding='utf-8') as f:
        rows = list(csv.DictReader(f))
    step = cq.importers.importStep(str(folder / 'corner.step')).val()
    parts = dict(zip((r['id'] for r in rows), step.Solids(), strict=True))
    require(step.isValid() and len(parts) == 45, 'right-front split model')
    for row in rows:
        s = parts[row['id']]
        check(s.Volume(), float(row['mm3']))
        b = s.BoundingBox()
        for dim, ref in zip((b.xmin, b.ymin, b.zmin, b.xmax, b.ymax, b.zmax),
                            row['extents'].split(), strict=True):
            check(dim, float(ref))


    bars=cq.importers.importStep(str(folder/'joined.step')).solids().vals()
    b={}
    for row,bar in zip(csv.DictReader((folder/'joined.csv').open()),bars,strict=True):
        check(bar.Volume(),float(row['mm3']))
        require(bar.isValid(),row['id'])
        b[row['id']]=bar
    one=b['RF_joined']
    for ear in ['RF_ear0','RF_ear1']:
        check(overlap(one,parts[ear]),parts[ear].Volume())
    for tag,part in parts.items():
        if not tag.startswith('RF_ear'):check(overlap(one,part),0)
    print('45 split parts and four separate uncut angles checked. Both RF ears contained in one RF angle.')
    print('Uncut RF plate vs 43 common parts. No measured positive volume at the installed position.')
    for body in [parts,dict(parts,RF_ear0=one,RF_ear1=one)]:
        print('RF uncut' if body is not parts else 'RF split alternative')
        station(body)

def station(parts):
    housing, wheel, keeper = [parts['RF_' + k] for k in ('housing', 'wheel', 'shield')]
    # A straight lower bit runs toward -Z from each head. Compare the six
    # swept envelopes with the installed housing and with bare brackets.
    blocked = []
    for i in range(6):
        bolt = parts[f'RF_up{i}']
        b = bolt.BoundingBox()
        center = ((b.xmin + b.xmax) / 2, (b.ymin + b.ymax) / 2, b.zmin)
        probe = cq.Solid.makeCylinder(4, 80, center, (0, 0, -1))
        for ear in ('RF_ear0', 'RF_ear1'):
            check(overlap(probe, parts[ear]), 0)
        check(bolt.distance(housing), 2.65)
        require(overlap(bolt.translate((0, 0, -3)), housing) > 6, 'bolt withdrawal')
        blocked.append(overlap(probe, housing))
    for actual, ref in zip(blocked, [589.617455] * 4 + [3799.247910, 3015.928947]):
        check(actual, ref)
    print('All six lower 8 x 80 bit gauges clear ears, hit housing.')
    print('Six bolt heads have 2.650 mm housing gap. All hit at 3 mm downward withdrawal.')

    # Test axial drift only as a geometric failure witness. A cylindrical
    # envelope bounds the full stroke from seated to wheel-face contact.
    for i in (0, 1):
        p, ear = parts[f'RF_pin{i}'], parts[f'RF_ear{i}']
        b = p.BoundingBox()
        check(p.distance(ear), 0.0275)
        check(p.distance(housing), 0.0025)
        shifted = p.translate((0, 0, 0.003))
        check(overlap(shifted, ear), 0)
        check(overlap(shifted, housing), 0.00640258)
        travel = p.distance(wheel)
        check(travel, 4)
        base = ((b.xmin + b.xmax) / 2, b.ymax, (b.zmin + b.zmax) / 2)
        sweep = cq.Solid.makeCylinder(b.xlen / 2, b.ylen + travel, base, (0, -1, 0))
        for target in (ear, housing, wheel):
            check(overlap(sweep, target), 0)
        check(p.translate((0, -travel, 0)).distance(wheel), 0)
        check(overlap(p.translate((0, -travel - 0.01, 0)), wheel), 0.28227230)
        engagement = b.ymax - ear.BoundingBox().ymin
        check(engagement, 4.5)
        check(engagement - travel, 0.5)
    print('Both pins: radial gaps 0.0275 ear, 0.0025 housing. +0.003 Z binds housing only.')
    print('Without pin retention, 4 mm outward float reaches wheel with 0.5 mm ear overlap.')

    # Straight outward wheel and housing translation, pins carried by housing.
    # The keeper alone suffices to disprove that path while installed.
    gap = wheel.distance(keeper)
    check(gap, 2.7)
    check(overlap(wheel.translate((0, -gap, 0)), keeper), 0)
    hit = overlap(wheel.translate((0, -engagement, 0)), keeper)
    check(hit, 2424.282509)
    print('Keeper gap %.3f. At %.3f mm pin disengagement, wheel/keeper overlap %.3f mm3.'
          % (gap, engagement, hit))
    print('Conditional rigid witnesses only. Pin capture and supported service remain open.')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('Usage: python3 -B seat73.py path/to/studies/g72/results')
    replay(Path(sys.argv[1]))
