# SPDX-License-Identifier: MIT
"""L50 local catch geometry audit, CadQuery 2.7.0. Supply the study directory.

The annulus is a local rigid witness of a 4 mm roof with a 30 mm opening.
It does not represent the entire roof, any physical impact, or installed fit.
"""
import csv
from hashlib import sha256
from math import cos, isclose, radians, tan
from pathlib import Path
import sys

import cadquery as cq


def check(x, reference):
    if not isclose(x, reference, abs_tol=1e-5, rel_tol=0):
        raise ValueError((x, reference))


def overlap(left, right):
    return sum(s.Volume() for s in left.intersect(right).Solids())


def run(folder):
    for ext, digest in (
        ('step', 'ec3a702e174c92a03575ba8e8252666527c7c500e5304bbe206acac3e0055701'),
        ('csv', '641fd956e2e793eaa6830555f85dfcf249f623666b144920776148f90a88e419'),
    ):
        if sha256((folder / ('catch50.' + ext)).read_bytes()).hexdigest() != digest:
            raise ValueError('Unexpected catch50.' + ext)
    with (folder / 'catch50.csv').open(encoding='utf-8', newline='') as f:
        rows = list(csv.DictReader(f))
    shape = cq.importers.importStep(str(folder / 'catch50.step')).val()
    parts = dict(zip((r['id'] for r in rows), shape.Solids(), strict=True))
    if not shape.isValid() or len(parts) != 33:
        raise ValueError('Invalid L50 exchange')
    for row in rows:
        body = parts[row['id']]
        check(body.Volume(), float(row['mm3']))
        for value, name in zip(body.Center().toTuple(), 'xyz'):
            check(value, float(row[name]))
    print('L50: 33 catch solids valid, volumes and centroids matched.')

    tie, cap = parts['tie50'], parts['cap50']
    roof = cq.Solid.makeCylinder(35, 4, (0, 0, 980.7)).cut(
        cq.Solid.makeCylinder(15, 6, (0, 0, 979.7)))
    # A small imposed tilt about X at the local aperture midplane, then
    # vertical displacement. The contact bound uses the lowest/highest
    # edge at each stop radius and the tilted plane's vertical thickness.
    angle = radians(0.50)
    tilted = roof.rotate((0, 0, 982.7), (1, 0, 982.7), 0.50)
    for name, stop, sign, flat_mm3, tilt_mm3 in (
        ('down', tie, -1, 4.75511464, 4.35013007),
        ('up', cap, 1, 6.78584013, 7.49041477),
    ):
        gap = roof.distance(stop)
        check(gap, 0.8)
        check(overlap(roof.translate((0, 0, sign * 0.8)), stop), 0)
        check(overlap(roof.translate((0, 0, sign * 0.81)), stop), flat_mm3)
        radius = stop.BoundingBox().xlen / 2
        limit = gap - radius * tan(angle) - 2 * (1 / cos(angle) - 1)
        check(overlap(tilted.translate((0, 0, sign * (limit - 0.001))), stop), 0)
        hit = overlap(tilted.translate((0, 0, sign * 0.70)), stop)
        check(hit, tilt_mm3)
        print('%s: flat %.3f mm, 0.50 deg first touch %.4f mm, overlap at 0.70 mm %.6f mm3'
              % (name, gap, limit, hit))

    # Straight withdrawal of the keyed upper yoke washer toward the
    # lower end of the post. The nut is assumed removed for this witness.
    washer = parts['MB5_up']
    for dz in (0, -10, -20, -28):
        check(overlap(washer.translate((0, 0, dz)), tie), 0)
    yoke = overlap(washer.translate((0, 0, -10)), parts['beam50'])
    check(yoke, 1093.42150560)
    for deg, reference in ((0.23, 0), (0.24, 0.00024464), (0.30, 0.02308768)):
        rotated = washer.rotate((0, 0, 0), (0, 0, 1), deg)
        check(overlap(rotated, tie), reference)
    print('MB5_up: 0.23 deg clear of tie, 0.24 deg binds. At -10 mm yoke overlap %.3f mm3.'
          % yoke)
    print('Local rigid checks only. Edge impact and independently supported service unresolved.')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('Usage: python3 -B catch73.py path/to/studies/l50')
    run(Path(sys.argv[1]))
