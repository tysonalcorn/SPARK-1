"""Independent S41 corner checks. Python 3.12 and CadQuery 2.7.0. Digital only."""
from pathlib import Path
from math import sin, cos, tan, radians, degrees, acos, pi, sqrt
from hashlib import sha256
from zipfile import ZipFile
from io import BytesIO, StringIO
import csv
import sys
import cadquery as cq
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common


def overlap(a, b):
    test = BRepAlgoAPI_Common(a.wrapped, b.wrapped)
    assert test.IsDone()
    return sum(abs(s.Volume()) for s in cq.Shape.cast(test.Shape()).Solids())


file = Path(sys.argv[1] if len(sys.argv) > 1 else 'inputs/SPARK-1-S41-review.zip')
digest = sha256(file.read_bytes()).hexdigest()
assert digest == '39121fe2dd702beaaa3b7efb63d26131670083da924e2da9b776dfc826714c91'
archive = ZipFile(file)
folder = 'studies/s41/results/'


def rows(key):
    return list(csv.DictReader(StringIO(archive.read(folder + key + '.csv').decode())))


tower = ZipFile(BytesIO(archive.read(folder + 'tower.zip')))
solids = cq.Shape.importBrep(BytesIO(tower.read('assembly.brep'))).Solids()
parts = {r['id']: s for r, s in zip(rows('tower'), solids, strict=True)}
corners = [key.removesuffix('_gusset') for key in parts if key.endswith('_gusset')]
assert len(parts) == 348 and len(corners) == 28
print('S41', digest)
print('Digital millimetres and mm^3. Unqualified, no physical release.')
print('U solids', len(parts), 'corner groups', len(corners))

# One local orientation taken from actual rail and post end faces.
tag = 'rib_218_-1_-1_'
a, n, m, r = (parts[key].translate((62, 115, -228)) for key in
              (tag + 'gusset', tag + 'rail_nut', tag + 'rail_M5', 'rib_-1_218'))
d = n.Center().y
assert abs(d - 10.65) < 1e-6
print(f'Axis {d:.3f}, nominal nut-tab gap {a.distance(n):.6f}, '
      f'axis 11 overlap {overlap(a, n.translate((0, .35, 0))):.8f}')

# On the seated square nut, first-contact x spans the tab edge at 2.375 mm.
# Nut reaches y = d + 4.5 sec(t) + 2.375 tan(t) there. Simplified rail half
# width is 5 at the nut corners, independent of the supplier section check.
tab_y = 14.75 + (1.50 - .90) * (16 - 14.75) / (2 - .90)
wall = pi / 4 - acos(5 / (4.5 * sqrt(2)))
def limit(t):
    return tab_y - 4.5 / cos(t) - 2.375 * tan(t)


lo, hi = 0., wall
for _ in range(48):
    mid = (lo + hi) / 2
    if limit(mid) > d:
        lo = mid
    else:
        hi = mid
wide = 3 + 2.75 + 9.50 / 2
print(f'Yaw first tab {degrees(hi):.6f} deg, first proxy wall {degrees(wall):.6f} deg')
print(f'Equal axes, wide head and free yaw to wall: {wide:.6f} < d < {limit(wall):.6f}, '
      f'best symmetric half window {(limit(wall) - wide) / 2:.6f}')
for yaw in (6.5, 6.75, 7.):
    turned = n.rotate((0, d, 0), (0, d, 1), yaw)
    print(f'{yaw:.2f} deg: nut-tab {overlap(a, turned):.9f}, nut-rail {overlap(r, turned):.9f}')
# Each installed station, one nut at a time. The second sign checks symmetry.
hits = []
for name in corners:
    angle = parts[name + '_gusset']
    for leg in ('rail', 'wall'):
        nut = parts[name + '_' + leg + '_nut']
        c = nut.Center()
        b = nut.BoundingBox()
        lengths = (b.xlen, b.ylen, b.zlen)
        assert all(abs(i - j) < 1e-5 for i, j in zip(sorted(lengths), (3, 9, 9)))
        axis = [0., 0., 0.]
        axis[lengths.index(min(lengths))] = 1.
        for sign in (-1, 1):
            hits.append(overlap(angle, nut.rotate(c, c + cq.Vector(*axis), sign * 6.75)))
print(f'Nut-tab >1e-5 at +/-6.75 deg: {sum(x > 1e-5 for x in hits)}/{len(hits)}, '
      f'min {min(hits):.9f}, max {max(hits):.9f}')

# Translate and tilt about a fixed grip plane. Allow the shank to pass all
# the way through the lip, including the elliptical projected major radius.
stack = [x for x in rows('bolt-stack') if x['type'] == 'bracket']
margins = []
for row in stack:
    t = radians(float(row['tilt_deg']))
    depth = 3 + float(row['d_grip']) + float(row['lip'])
    margins.append(2.63 - float(row['bias_mm']) - depth * tan(t) - 2.5 / cos(t))
print('Bracket lateral failures:', sum(float(x['radial_mm']) < 0 for x in stack),
      'reported,', sum(x < 0 for x in margins), 'through lip, of', len(stack))
t = radians(.5)
tilt = m.rotate((0, 0, 3), (0, 1, 3), -.5).translate((.1, 0, 0))
print(f'0.10 mm and 0.50 deg, nominal grip: near margin {.13-.1-3*tan(t):.6f}, '
      f'far margin {2.63-.1-4.5*tan(t)-2.5/cos(t):.6f}, rib overlap {overlap(r, tilt):.9f}')
print(f'Lowest gross tip past nut {7.8 - 3.1 - 1.65 - 3:.3f}, '
      f'lowest floor gap {6.34 - 8.2 + 2.9:.3f}, gross nut pitches {3/.8:.2f}')
print(f'45 deg web alternative: square edge shortfall {4.5 - (10 - 4.5 - 1.5/sqrt(2)):.6f}, '
      f'2 deg slope across lip bearing span only {(4.5-2.63)*tan(radians(2)):.6f}')
