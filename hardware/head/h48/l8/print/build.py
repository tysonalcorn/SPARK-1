"""Rebuild C7B inspection plates from native solids or verify without writing outputs."""
import argparse
import csv
import hashlib
import io
import tempfile
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import cadquery as cq
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components

HERE = Path(__file__).resolve().parent
NATIVE = HERE.parent / 'native' / 'C7B.zip'
PIN = 'b21379f066e21c0699e9907b4b9f303445301686eafa77289d8a179357636fe3'
FIELDS = [('normal', '<f4', 3), ('tri', '<f4', (3, 3)), ('attribute', '<u2')]


def sha(blob):
    return hashlib.sha256(blob).hexdigest()


def native():
    with ZipFile(NATIVE) as package:
        solids = package.read('installed.brep')
        assert sha(solids) == PIN and not package.testzip()
        ids = package.read('installed.txt').decode().splitlines()
        parts = list(csv.DictReader(io.StringIO(package.read('home.csv').decode())))
    assert ids == [row['id'] for row in parts] and len(set(ids)) == 801
    bodies = cq.Shape.importBrep(io.BytesIO(solids)).Solids()
    return dict(zip(ids, zip(parts, bodies, strict=True), strict=True))


def orient(ident, pose, shape, path):
    # Reproduce the original STL export precision and float32 vertex transform.
    shape.exportStl(str(path), tolerance=.026, angularTolerance=.09,
                    relative=False, parallel=False)
    raw = path.read_bytes()
    facets = np.frombuffer(raw[84:], dtype=FIELDS).copy()
    rot = {'up': np.eye(3), 'flip': np.diag([1, -1, -1]),
           'face': np.array([[0, 0, 1], [0, 1, 0], [-1, 0, 0]]),
           'aft': np.array([[0, 0, -1], [0, 1, 0], [1, 0, 0]])}[pose]
    if ident in ('C7_blind_panel', 'C7_cover'):
        a = np.radians(-46)
        rot = rot @ np.array([[np.cos(a), -np.sin(a), 0],
                              [np.sin(a), np.cos(a), 0], [0, 0, 1]])
    assert abs(np.linalg.det(rot) - 1) < 1e-10
    tri = facets['tri'].astype(float)
    points = tri.reshape(-1, 3) @ rot.T
    middle = (points.min(0) + points.max(0)) / 2.
    shift = np.array([128 - middle[0], 128 - middle[1], -points[:, 2].min()])
    facets['tri'] = (tri @ rot.T + shift).reshape(-1, 3, 3)
    facets['normal'] = facets['normal'] @ rot.T
    return raw[:84] + facets.tobytes(), rot, shift


def geometry(data):
    f = np.frombuffer(data[84:], dtype=FIELDS)
    assert int.from_bytes(data[80:84], 'little') == len(f)
    points, index = np.unique(f['tri'].astype(float).reshape(-1, 3),
                              axis=0, return_inverse=True)
    faces = index.reshape(-1, 3)
    edges = np.vstack([faces[:, [k, (k+1) % 3]] for k in range(3)])
    enc = edges[:, 0] * len(points) + edges[:, 1]
    opposite = edges[:, 1] * len(points) + edges[:, 0]
    assert len(np.unique(enc)) == len(enc)
    assert np.array_equal(np.sort(enc), np.sort(opposite))
    graph = csr_matrix((np.ones(len(edges)), (edges[:, 0], edges[:, 1])),
                       shape=(len(points), len(points)))
    assert connected_components(graph, directed=False, return_labels=False) == 1
    a, b, c = points[faces].transpose(1, 0, 2)
    cross = np.cross(b-a, c-a)
    assert (np.linalg.norm(cross, axis=1) > 1e-9).all()
    assert ((cross * f['normal']).sum(axis=1) > 0).all()
    volume = (a * cross).sum() / 6
    assert volume > 0 and np.isfinite(points).all()
    assert abs(points[:, 2].min()) < 1e-5 and points[:, 2].max() <= 256.
    assert np.max(abs((points.min(0) + points.max(0))[:2] / 2 - 128)) < .0001
    dims = np.ptp(points, axis=0)
    margin = 128 - max(dims[:2]) / 2 - 8
    assert margin > 5
    return len(f), volume, dims, margin


def package(meshes):
    data = io.BytesIO()
    with ZipFile(data, 'w') as archive:
        for name, blob in sorted(meshes.items()):
            info = ZipInfo(name)
            info.compress_type = ZIP_DEFLATED
            info.create_system = 3
            archive.writestr(info, blob, compresslevel=9)
    return data.getvalue()


def fmt(values):
    return ' '.join(f'{n:.12f}' for n in values.flatten())


def run(write):
    assert __debug__, 'Use Python without optimization.'
    parts = native()
    with (HERE/'jobs.csv').open(encoding='utf-8') as stream:
        jobs = list(csv.DictReader(stream))
    rows, meshes = [], {}
    with tempfile.TemporaryDirectory() as tmp:
        for job in jobs:
            ident, pose = job['name'].split('__')
            part, body = parts[ident]
            assert body.isValid()
            blob, rot, shift = orient(ident, pose, body, Path(tmp)/'gauge.stl')
            count, volume, dims, edge = geometry(blob)
            error = 100 * (volume/body.Volume() - 1)
            assert abs(error) < .1
            name = job['name'] + '.stl'
            meshes[name] = blob
            rows.append(dict(id=ident, member=name, position=list(parts).index(ident)+1,
                             pose=pose, triangles=count, installed_g=part['gram'],
                             native_mm3=f'{body.Volume():.5f}', volume_error_pct=f'{error:.6f}',
                             extents_mm=fmt(dims), edge_less_8_mm=f'{edge:.4f}',
                             rotation=fmt(rot), translation_mm=fmt(shift), sha256=sha(blob)))
            print(name, count, f'{error:+.6f}%', f'{edge:.3f} mm')
    assert len(meshes) == len(rows) == len(set(r['id'] for r in rows)) == 10
    result = io.StringIO()
    table = csv.DictWriter(result, fieldnames=rows[0], lineterminator='\n')
    table.writeheader()
    table.writerows(rows)
    index = result.getvalue().encode()
    bindings = HERE/'bindings.csv'
    plates = HERE/'L8-oriented.zip'
    if write:
        packed = package(meshes)
        bindings.write_bytes(index)
        plates.write_bytes(packed)
    assert bindings.read_bytes() == index
    with ZipFile(plates) as z:
        assert z.namelist() == sorted(meshes)
        assert all(z.read(k) == v for k, v in meshes.items())
    print('10 native exports match all packaged members and bindings.')
    print('Nominal installed allocation g', round(sum(float(r['installed_g']) for r in rows), 3))
    print('Historical hours', round(sum(float(j['seconds']) for j in jobs) / 3600, 3))
    for field in ['grams', 'part_g', 'support_g', 'brim_g']:
        print(field, round(sum(float(j[field]) for j in jobs), 4))
    print('Historical edge and prime-line gap mm',
          *(min(float(j[k]) for j in jobs) for k in ['min_edge', 'min_prime_line_gap']))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Use Python without optimization.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true', help='Replace the mesh ZIP and bindings CSV')
    run(parser.parse_args().write)
