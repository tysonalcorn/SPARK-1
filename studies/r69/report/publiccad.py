# SPDX-License-Identifier: MIT
"""Offline R69 negative controls. Pass the directory containing the two STEP files."""
import argparse
import hashlib
import io
import math
from pathlib import Path
import re

# Byte count, digest, record count, expected volumes in STEP occurrence order (mm³).
palm, jaw, lever, stem = 118*29*55, 9881.058318, math.pi*12.5**2*120, math.pi*16**2*68
cases = {
    'swing90': (165331, 'c97771dadbe319027c674a4e215ed4fb6f19011ee47beba5b588f13cb29498b8', 3360,
                [832*44*2050] + [190*1800*2400]*2 + [lever, stem]*2 + [jaw, jaw, palm]),
    'grip25': (878107, 'c145217b77e5a30bae860aae5929129dd731246fd6bca4d05dae8d6d1dd9b3e1', 17492,
               [8025.6] + [113.970471]*4 + [13093.862599, palm, 79.030690, 79.030690,
               5186.186399, 18045.263191] + [113.970471]*8 + [jaw, jaw, lever]),
}


def check(ok, message):
    if not ok:
        raise ValueError(message)


def screen(raw, name):
    size, digest, count, volumes = cases[name]
    check(len(raw) == size and hashlib.sha256(raw).hexdigest() == digest, name + ' changed, review again')
    s = raw.decode('ascii')
    check(re.fullmatch(r"[A-Za-z0-9 #$'()*,+.\-:;=_{}\n]+", s), 'unexpected character')
    check(s.startswith('ISO-10303-21;\nHEADER;') and s.count('ENDSEC;') == 2 and
          s.endswith('ENDSEC;\nEND-ISO-10303-21;\n'), 'exchange boundary')
    _, data = s.split('\nDATA;\n')
    ids = re.findall(r'#(\d+)\s*=', data)
    check(list(map(int, ids)) == list(range(1, count + 1)), 'entity numbering')
    check(data.count('MANIFOLD_SOLID_BREP(') == len(volumes), 'unexpected body count')
    print(name, size, 'bytes', count, 'records', digest)


def replay(raw, name):
    import cadquery as cq
    from OCP.IFSelect import IFSelect_RetDone
    from OCP.STEPControl import STEPControl_Reader
    reader = STEPControl_Reader()
    check(reader.ReadStream(name + '.step', io.BytesIO(raw)) == IFSelect_RetDone, 'STEP read')
    check(reader.TransferRoots() > 0, 'STEP transfer')
    shapes = cq.Shape.cast(reader.OneShape()).Solids()
    expected = cases[name][-1]
    check(len(shapes) == len(expected), 'reimport count')
    for solid, volume in zip(shapes, expected):
        check(solid.isValid() and abs(solid.Volume()-volume) < 0.001, 'invalid or reordered solid')
        check(all(f.geomType() in {'PLANE', 'CYLINDER'} for f in solid.Faces()), 'surface type')
    # Upper jaw, lower jaw, palm, lever. Zero-based indices from S64 exchange orders.
    if name == 'swing90':
        indices = (7, 8, 9, 3)
        expected_hits = [(0, 4.118950), (0, 4.118950), (454.266322, 0)]
    else:
        indices = (19, 20, 6, 21)
        expected_hits = [(64.475989, 0), (64.475930, 0), (0, 9.5)]
    bar = shapes[indices[-1]]
    print(len(shapes), 'valid solids, failed fit')
    for part, ix, (target, sep) in zip(('upper', 'lower', 'palm'), indices[:3], expected_hits):
        a = shapes[ix]
        overlap = sum(abs(v.Volume()) for v in a.intersect(bar).Solids())
        gap = a.distance(bar)
        check(abs(overlap-target) < 0.001 and abs(gap-sep) < 0.0001, part + ' contact changed')
        print(f'  {part} overlap {overlap:.4f} mm3, clearance {gap:.5f} mm')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('directory', type=Path)
    ap.add_argument('--text-only', action='store_true', help='check identities and structure only')
    arg = ap.parse_args()
    root = arg.directory
    if (root / 'exchange').is_dir():
        root = root / 'exchange'
    for stem_name in cases:
        contents = (root / (stem_name + '.step')).read_bytes()
        screen(contents, stem_name)
        if not arg.text_only:
            replay(contents, stem_name)
