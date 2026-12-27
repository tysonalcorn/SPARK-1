# SPDX-License-Identifier: MIT
"""G71 local keyway audit. Run with Python and the directory holding web.step.

Uses CadQuery 2.7.0. Axle is +Y in millimetres. Only the three exchange
solids are replayed here. The former closed-web control is a geometric
witness at the inboard lip. Full panel and brake service are outside scope.
"""
from hashlib import sha256
from math import asin, atan2, degrees, hypot, isclose
from pathlib import Path
import sys

import cadquery as cq


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def near(x, expected, tolerance=1e-6):
    check(isclose(x, expected, abs_tol=tolerance, rel_tol=0), (x, expected))


def common(left, right):
    return sum(part.Volume() for part in left.intersect(right).Solids())


def audit(path):
    check(sha256(path.read_bytes()).hexdigest() ==
          'aeb425b7fe52dc2d04eb6c792664f1bb196c33e8ae6d50426be08524897069ac',
          'Need the unmodified G71 web.step')
    group = cq.importers.importStep(str(path)).val()
    rim, key, shaft = group.Solids()
    check(group.isValid(), 'invalid exchange')
    for solid, expected in zip((rim, key, shaft), (171726.835308, 604.8, 37141.248145)):
        near(solid.Volume(), expected, 1e-4)

    # Identify the two axial keyway flanks by their planar extents.
    flanks = []
    for face in rim.Faces():
        b = face.BoundingBox()
        if (face.geomType() == 'PLANE' and b.zlen < 1e-6 and
                b.xmin > 9 and b.xmax < 13 and b.ylen > 19):
            near(b.ymin, 230.05)
            near(b.ymax, 250)
            flanks.append(b.zmin)
    bottom, top = sorted(flanks)
    k = key.BoundingBox()
    gap = min(k.zmin - bottom, top - k.zmax)
    near(gap, 0.02)
    near(k.ylen, 16.8)
    near(k.xlen * k.zlen * k.ylen, key.Volume())
    near(common(key, shaft), 0)
    near(key.distance(shaft), 0)
    near(rim.distance(shaft), 0)

    # In the frame of the withdrawing rim, the fixed rectangular key
    # sweeps an exact prism. A full radius-10 shaft envelope overbounds
    # all overlapping shaft material as the flange moves further inboard.
    swept = cq.Solid.makeBox(k.xlen, k.ylen + 110, k.zlen,
                             (k.xmin, k.ymin - 110, k.zmin))
    envelope = cq.Solid.makeCylinder(10, 102.7 + 110, (0, 36.8, 75), (0, 1, 0))
    near(common(swept, rim), 0)
    near(common(envelope, rim), 0)
    near(common(shaft.cut(envelope), rim), 0)
    # A key following the web outward instead is captured by the shaft.
    jam = common(shaft, key.translate((0, 0.5, 0)))
    near(jam, 8.03497658)
    # The old 6.3 x 17 x 6 key began at Y231. Its first 0.10 mm
    # meets the old uncut web outside the radius-10 shaft bore.
    lip = cq.Solid.makeBox(6.3, 0.1, 6, (6.5, 231, 72)).cut(envelope)
    near(lip.Volume(), 1.77125586)

    # Angular limit from the extreme outer corner touching the flank.
    z = k.zmax - 75
    angle = degrees(asin((top - 75) / hypot(k.xmax, z)) - atan2(z, k.xmax))
    overlaps = []
    for clock, cost, expected in ((0.09, 0, 0), (0.10, 0, 0.01580288),
                                   (0.08, 0.01, 0.26791025)):
        turned = rim.rotate((0, 0, 75), (0, 1, 75), clock)
        gauge = cq.Solid.makeBox(k.xlen, k.ylen, k.zlen + 2 * cost,
                                 (k.xmin, k.ymin, k.zmin - cost))
        overlaps.append(common(turned, gauge))
        near(overlaps[-1], expected, 1e-5)
    # Independent eccentric bore challenge. No specified running fit.
    offaxis = common(rim.translate((0.01, 0, 0)), shaft)
    check(offaxis > 0.1, 'unexpected radial play')
    print('G71 local STEP: 3 valid solids; former lip witness %.6f mm3' % lip.Volume())
    print('Axial key and shaft sweep 0-110 mm: zero positive volume, zero bore allowance')
    print('Key carried 0.50 mm: %.6f mm3 interference with shaft' % jam)
    print('Flank gap %.3f mm/side; first ideal corner contact %.6f deg' % (gap, angle))
    print('Overlap mm3 at 0.09, 0.10, 0.08 deg (+0.01 mm/side last): %.6f %.6f %.6f' %
          tuple(overlaps))
    print('Bore shifted +0.010 mm in X: %.6f mm3 shaft interference' % offaxis)
    print('Local rigid geometry only. Covered service and loaded retention remain blocked.')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('Usage: python key72.py path/to/studies/g71/results')
    audit(Path(sys.argv[1]) / 'web.step')
